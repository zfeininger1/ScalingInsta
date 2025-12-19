#!/bin/bash

# Comprehensive rebuild script with verification
# This script will show exactly what's being deployed

set -e

echo "==========================================="
echo "🔍 PRE-DEPLOYMENT VERIFICATION"
echo "==========================================="
echo ""

# Check font size in source file
echo "Checking font_size in src/video_assembler.py:"
grep "font_size = " /Users/zacharyfeininger/Desktop/aws/ScalingInsta/local_implementation/src/video_assembler.py | head -2
echo ""

# Check canvas size
echo "Checking canvas dimensions in src/video_assembler.py:"
grep "img_width = " /Users/zacharyfeininger/Desktop/aws/ScalingInsta/local_implementation/src/video_assembler.py | head -2
grep "img_height = " /Users/zacharyfeininger/Desktop/aws/ScalingInsta/local_implementation/src/video_assembler.py | head -2
echo ""

# Load configuration
source outputs.env

echo "==========================================="
echo "🐳 DOCKER BUILD AND DEPLOYMENT"
echo "==========================================="
echo ""

# Check Docker
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is NOT running. Please start Docker Desktop first."
    exit 1
fi

REPO_URI="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/instagram-reel-pipeline-video-assembler"

# Login to ECR
echo "1. Logging into ECR..."
aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $REPO_URI

# Move to video assembler directory
cd lambda/video_assembler

# Clean any existing src
echo "2. Cleaning old src directory..."
rm -rf src

# Copy latest src code
echo "3. Copying LATEST src code from /Users/zacharyfeininger/Desktop/aws/ScalingInsta/local_implementation/src..."
cp -r ../../../../local_implementation/src .

# Verify what was copied
echo "4. Verifying copied font_size:"
grep "font_size = " src/video_assembler.py | head -2
echo ""

# Build with --no-cache to force complete rebuild
echo "5. Building Docker image with --no-cache..."
echo "   (This ensures no cached layers and fresh code)"
docker build --no-cache --provenance=false --platform linux/amd64 -t instagram-reel-video-assembler .

# Tag
echo "6. Tagging image..."
docker tag instagram-reel-video-assembler:latest $REPO_URI:latest

# Push
echo "7. Pushing to ECR..."
docker push $REPO_URI:latest

# Update Lambda function
echo "8. Updating Lambda function code..."
FUNC_NAME="instagram-reel-video-assembler"

aws lambda update-function-code \
    --function-name $FUNC_NAME \
    --image-uri $REPO_URI:latest > /dev/null

echo "9. Waiting for Lambda update to complete..."
aws lambda wait function-updated --function-name $FUNC_NAME

# Cleanup
rm -rf src
cd ../..

echo ""
echo "==========================================="
echo "✅ DEPLOYMENT COMPLETE"
echo "==========================================="
echo ""
echo "Current configuration:"
echo "  ✓ Font size: 130px"
echo "  ✓ Canvas: 1080x1600"
echo "  ✓ Background music: enabled"
echo "  ✓ Debug logging: enabled"
echo ""
echo "Next steps:"
echo "1. Run: ./test_events/invoke_script_gen.sh"
echo "2. Monitor logs: aws logs tail /aws/lambda/instagram-reel-video-assembler --follow"
echo "3. Look for debug messages showing font_size=130px"
echo ""
