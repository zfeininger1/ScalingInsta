#!/bin/bash

# Script to update IAM role to allow script generator to invoke audio generator
# Usage: ./update_lambda_permissions.sh

set -e

# Load existing configuration
if [ -f "outputs.env" ]; then
    source outputs.env
else
    echo "❌ outputs.env not found. Please run deploy_infrastructure.sh first."
    exit 1
fi

IAM_ROLE_NAME="reel-pipeline-lambda-role"
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

echo "=========================================="
echo "👤 Updating IAM Role for Lambda Invocation"
echo "=========================================="
echo "   Region: $AWS_REGION"
echo "   Role: $IAM_ROLE_NAME"
echo ""

# Get current secret ARN (handles both OpenAI and Gemini if they exist)
SECRET_ARN_ELEVENLABS=$(aws secretsmanager describe-secret --secret-id $SECRET_NAME --region $AWS_REGION --query ARN --output text)

# Build secrets array
SECRETS_RESOURCE="[\"$SECRET_ARN_ELEVENLABS\""

if [ -n "$SECRET_NAME_OPENAI" ]; then
    SECRET_ARN_OPENAI=$(aws secretsmanager describe-secret --secret-id $SECRET_NAME_OPENAI --region $AWS_REGION --query ARN --output text 2>/dev/null || echo "")
    if [ -n "$SECRET_ARN_OPENAI" ]; then
        SECRETS_RESOURCE="$SECRETS_RESOURCE, \"$SECRET_ARN_OPENAI\""
    fi
fi

SECRETS_RESOURCE="$SECRETS_RESOURCE]"

# Create updated policy with Lambda invocation permissions
CUSTOM_POLICY="{
  \"Version\": \"2012-10-17\",
  \"Statement\": [
    {
      \"Effect\": \"Allow\",
      \"Action\": [
        \"s3:GetObject\",
        \"s3:PutObject\",
        \"s3:ListBucket\"
      ],
      \"Resource\": [
        \"arn:aws:s3:::$S3_BUCKET_NAME\",
        \"arn:aws:s3:::$S3_BUCKET_NAME/*\"
      ]
    },
    {
      \"Effect\": \"Allow\",
      \"Action\": [
        \"dynamodb:PutItem\",
        \"dynamodb:GetItem\",
        \"dynamodb:UpdateItem\",
        \"dynamodb:Query\"
      ],
      \"Resource\": [
        \"arn:aws:dynamodb:$AWS_REGION:*:table/$DYNAMODB_TABLE_NAME\",
        \"arn:aws:dynamodb:$AWS_REGION:*:table/$DYNAMODB_TABLE_NAME/index/*\"
      ]
    },
    {
      \"Effect\": \"Allow\",
      \"Action\": [
        \"secretsmanager:GetSecretValue\"
      ],
      \"Resource\": $SECRETS_RESOURCE
    },
    {
      \"Effect\": \"Allow\",
      \"Action\": [
        \"lambda:InvokeFunction\"
      ],
      \"Resource\": [
        \"arn:aws:lambda:$AWS_REGION:$AWS_ACCOUNT_ID:function:instagram-reel-audio-generator\",
        \"arn:aws:lambda:$AWS_REGION:$AWS_ACCOUNT_ID:function:instagram-reel-script-generator\",
        \"arn:aws:lambda:$AWS_REGION:$AWS_ACCOUNT_ID:function:instagram-reel-video-assembler\"
      ]
    }
  ]
}"

echo "🔄 Updating IAM Role Policy..."
aws iam put-role-policy \
  --role-name $IAM_ROLE_NAME \
  --policy-name reel-pipeline-lambda-policy \
  --policy-document "$CUSTOM_POLICY"

echo "   ✅ IAM Policy updated with Lambda invocation permissions."
echo ""
echo "🎉 Done! Script generator can now invoke audio generator Lambda."
