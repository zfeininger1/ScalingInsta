#!/bin/bash

# Lambda Deployment Script
# Deploys Script Generator and Audio Generator (Zip-based)
# Checks for Docker to deploy Video Assembler (Container-based)

set -e

# Load configuration
source outputs.env

echo "=========================================="
echo "🚀 Deploying Lambda Functions"
echo "=========================================="
echo "   Region: $AWS_REGION"
echo "   Role: $LAMBDA_ROLE_ARN"
echo ""

# Function to deploy zip-based lambda
deploy_zip_lambda() {
    local func_name=$1
    local dir_name=$2
    local handler=$3
    local timeout=$4
    local env_vars=$5
    
    echo "📦 Deploying $func_name..."
    
    # Create zip file
    cd lambda/$dir_name
    # Install deps to package if needed (skipping for now as they use standard libs or layers, 
    # but for audio_generator we need elevenlabs. 
    # Ideally we'd install to a target dir and zip, but for simplicity we'll assume layers or simple zip for now.
    # Wait, audio_generator needs 'elevenlabs' package. We should install it.
    
    # Clean package dir
    rm -rf package
    mkdir -p package
    # Install deps to package if needed
    # We use --platform manylinux2014_x86_64 to ensure we get linux binaries (needed for pydantic_core in openai)
    # We use --only-binary=:all: to avoid compiling source packages which might fail or produce wrong binaries
    pip install -r requirements.txt --target ./package --platform manylinux2014_x86_64 --implementation cp --python-version 3.10 --only-binary=:all: --upgrade --quiet
    cd package
    zip -r ../function.zip . > /dev/null
    cd ..
    # Zip all python files (lambda_function.py and any shared modules)
    zip -g function.zip *.py > /dev/null
    
    # Create or Update Lambda
    if aws lambda get-function --function-name $func_name > /dev/null 2>&1; then
        echo "   Updating existing function code..."
        aws lambda update-function-code --function-name $func_name --zip-file fileb://function.zip > /dev/null
        
        echo "   Waiting for update to complete..."
        aws lambda wait function-updated --function-name $func_name
        
        echo "   Updating configuration..."
        aws lambda update-function-configuration \
            --function-name $func_name \
            --environment "Variables={$env_vars}" \
            --timeout $timeout \
            --handler $handler > /dev/null
            
        echo "   Waiting for configuration update..."
        aws lambda wait function-updated --function-name $func_name
    else
        echo "   Creating new function..."
        aws lambda create-function \
            --function-name $func_name \
            --runtime python3.10 \
            --role $LAMBDA_ROLE_ARN \
            --handler $handler \
            --timeout $timeout \
            --zip-file fileb://function.zip \
            --environment "Variables={$env_vars}" > /dev/null
            
        echo "   Waiting for creation to complete..."
        aws lambda wait function-active --function-name $func_name
    fi
    
    # Cleanup
    rm function.zip
    rm -rf package
    cd ../..
    
    echo "   ✅ $func_name deployed successfully"
    echo ""
}

# 1. Deploy Script Generator
# Copy shared code
echo "   Copying shared code..."
cp ../../local_implementation/src/script_factory.py lambda/script_generator/

# Needs S3_BUCKET_NAME, DYNAMODB_TABLE_NAME, SECRET_NAME_OPENAI
ENV_VARS="S3_BUCKET_NAME=$S3_BUCKET_NAME,DYNAMODB_TABLE_NAME=$DYNAMODB_TABLE_NAME,SECRET_NAME_OPENAI=$SECRET_NAME_OPENAI"
deploy_zip_lambda "instagram-reel-script-generator" "script_generator" "lambda_function.lambda_handler" 30 "$ENV_VARS"

# Cleanup shared code
rm lambda/script_generator/script_factory.py

# 2. Deploy Audio Generator
# Needs S3_BUCKET_NAME, DYNAMODB_TABLE_NAME, SECRET_NAME
ENV_VARS="S3_BUCKET_NAME=$S3_BUCKET_NAME,DYNAMODB_TABLE_NAME=$DYNAMODB_TABLE_NAME,SECRET_NAME=$SECRET_NAME"
deploy_zip_lambda "instagram-reel-audio-generator" "audio_generator" "lambda_function.lambda_handler" 300 "$ENV_VARS"

echo "✅ Zip-based Lambdas deployed!"
echo ""

# 3. Deploy Video Assembler (Docker)
echo "🐳 Checking Docker for Video Assembler deployment..."
if docker info > /dev/null 2>&1; then
    echo "   Docker is running. Proceeding with build..."
    
    REPO_URI="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/instagram-reel-pipeline-video-assembler"
    
    # Login to ECR
    aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $REPO_URI
    
    # Build
    cd lambda/video_assembler
    # We need to copy src/ to here temporarily for the build context if it's not already handled
    # The Dockerfile expects 'src' in the build context. 
    # We should run build from the infrastructure root or copy src.
    # Let's copy src to lambda/video_assembler/src
    cp -r ../../../../local_implementation/src .
    
    docker build --provenance=false --platform linux/amd64 -t instagram-reel-video-assembler .
    docker tag instagram-reel-video-assembler:latest $REPO_URI:latest
    
    # Push
    docker push $REPO_URI:latest
    
    # Deploy Lambda
    FUNC_NAME="instagram-reel-video-assembler"
    ENV_VARS="S3_BUCKET_NAME=$S3_BUCKET_NAME,DYNAMODB_TABLE_NAME=$DYNAMODB_TABLE_NAME"
    
    if aws lambda get-function --function-name $FUNC_NAME > /dev/null 2>&1; then
        echo "   Updating existing function..."
        aws lambda update-function-code --function-name $FUNC_NAME --image-uri $REPO_URI:latest > /dev/null
    else
        echo "   Creating new function..."
        aws lambda create-function \
            --function-name $FUNC_NAME \
            --package-type Image \
            --code ImageUri=$REPO_URI:latest \
            --role $LAMBDA_ROLE_ARN \
            --timeout 900 \
            --memory-size 2048 \
            --environment "Variables={$ENV_VARS}" > /dev/null
    fi
    
    # Cleanup
    rm -rf src
    cd ../..
    
    echo "   ✅ Video Assembler deployed successfully"
else
    echo "   ❌ Docker is NOT running. Skipping Video Assembler deployment."
    echo "   ⚠️  Please start Docker Desktop and run this script again to deploy the Video Assembler."
fi

echo ""
echo "=========================================="
echo "✅ Deployment Process Complete"
echo "=========================================="
