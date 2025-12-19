#!/bin/bash
set -e

# Configuration
AWS_REGION="us-east-1"
ECR_REPO_NAME="instagram-reel-youtube-uploader"
LAMBDA_FUNCTION_NAME="instagram-reel-youtube-uploader"
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
IMAGE_URI="${ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${ECR_REPO_NAME}:latest"

echo "🚀 Starting deployment for Docker-based Lambda: $LAMBDA_FUNCTION_NAME"

# 1. Login to ECR
echo "🔑 Logging into ECR..."
aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin ${ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com

# 2. Create Repository if it doesn't exist
echo "📦 Checking ECR repository..."
aws ecr describe-repositories --repository-names $ECR_REPO_NAME --region $AWS_REGION > /dev/null 2>&1 || \
    aws ecr create-repository --repository-name $ECR_REPO_NAME --region $AWS_REGION

# 3. Build Docker Image
echo "🔨 Building Docker image..."
cd lambda/youtube_uploader
# --provenance=false is critical for AWS Lambda compatibility on newer Docker versions
docker build --platform linux/amd64 --provenance=false -t $ECR_REPO_NAME .
docker tag $ECR_REPO_NAME:latest $IMAGE_URI
cd ../..

# 4. Push to ECR
echo "⬆️  Pushing image to ECR..."
docker push $IMAGE_URI

# 5. Create/Update Lambda Function
echo "λ  Updating Lambda function..."

# Check if function exists
if aws lambda get-function --function-name $LAMBDA_FUNCTION_NAME --region $AWS_REGION > /dev/null 2>&1; then
    echo "   Function exists, updating code..."
    aws lambda update-function-code \
        --function-name $LAMBDA_FUNCTION_NAME \
        --image-uri $IMAGE_URI \
        --region $AWS_REGION
    
    # Wait for update to complete
    echo "   Waiting for update to finish..."
    aws lambda wait function-updated --function-name $LAMBDA_FUNCTION_NAME --region $AWS_REGION
else
    echo "   Function does not exist, creating..."
    
    # Role creation (if not exists - simplified check)
    ROLE_NAME="youtube-uploader-lambda-role"
    ROLE_ARN="arn:aws:iam::${ACCOUNT_ID}:role/${ROLE_NAME}"
    
    # You might need to create role manually if this fails, but assuming role exists from previous steps or you'll run setup.sh
    
    aws lambda create-function \
        --function-name $LAMBDA_FUNCTION_NAME \
        --package-type Image \
        --code ImageUri=$IMAGE_URI \
        --role $ROLE_ARN \
        --timeout 900 \
        --memory-size 2048 \
        --environment "Variables={S3_BUCKET_NAME=instagram-reel-pipeline-a60ad994,DYNAMODB_TABLE_NAME=ReelGenerationJobs,SECRET_NAME_CHANNEL_1=youtube-channel-1-cookies,SECRET_NAME_CHANNEL_2=youtube-channel-2-cookies,VIDEO_PRIVACY_STATUS=public}" \
        --region $AWS_REGION
fi

echo "✅ Deployment complete!"
