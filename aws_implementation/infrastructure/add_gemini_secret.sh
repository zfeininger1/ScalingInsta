#!/bin/bash

# Script to add Google Gemini API Key to Secrets Manager and update IAM
# Usage: ./add_gemini_secret.sh

set -e

# Load existing configuration
if [ -f "outputs.env" ]; then
    source outputs.env
else
    echo "❌ outputs.env not found. Please run deploy_infrastructure.sh first."
    exit 1
fi

GEMINI_API_KEY="REDACTED"
BUCKET_SUFFIX=${S3_BUCKET_NAME##*-}
SECRET_NAME_GEMINI="gemini-api-key-${BUCKET_SUFFIX}"
IAM_ROLE_NAME="reel-pipeline-lambda-role"

echo "=========================================="
echo "🔐 Adding Gemini API Key to Infrastructure"
echo "=========================================="
echo "   Region: $AWS_REGION"
echo "   Secret Name: $SECRET_NAME_GEMINI"
echo ""

# 1. Create Secret
echo "📦 Creating Secret..."
if aws secretsmanager describe-secret --secret-id $SECRET_NAME_GEMINI --region $AWS_REGION > /dev/null 2>&1; then
    echo "   Secret already exists. Updating..."
    aws secretsmanager put-secret-value \
        --secret-id $SECRET_NAME_GEMINI \
        --secret-string "{\"api_key\":\"$GEMINI_API_KEY\"}" \
        --region $AWS_REGION > /dev/null
else
    aws secretsmanager create-secret \
        --name $SECRET_NAME_GEMINI \
        --description "Google Gemini API key for Script Generator" \
        --secret-string "{\"api_key\":\"$GEMINI_API_KEY\"}" \
        --region $AWS_REGION > /dev/null
fi

SECRET_ARN_GEMINI=$(aws secretsmanager describe-secret --secret-id $SECRET_NAME_GEMINI --region $AWS_REGION --query ARN --output text)
echo "   ✅ Secret ARN: $SECRET_ARN_GEMINI"
echo ""

# 2. Update IAM Policy
echo "👤 Updating IAM Role Policy..."

# Re-construct the policy with ALL secrets (ElevenLabs, OpenAI, Gemini)
# We keep OpenAI secret access just in case, but prioritize Gemini.
SECRET_ARN_ELEVENLABS=$(aws secretsmanager describe-secret --secret-id $SECRET_NAME --region $AWS_REGION --query ARN --output text)

# Check if OpenAI secret exists to include it (optional, but good for backward compatibility if we revert)
if [ -n "$SECRET_NAME_OPENAI" ]; then
    SECRET_ARN_OPENAI=$(aws secretsmanager describe-secret --secret-id $SECRET_NAME_OPENAI --region $AWS_REGION --query ARN --output text)
    SECRETS_RESOURCE="[\"$SECRET_ARN_ELEVENLABS\", \"$SECRET_ARN_OPENAI\", \"$SECRET_ARN_GEMINI\"]"
else
    SECRETS_RESOURCE="[\"$SECRET_ARN_ELEVENLABS\", \"$SECRET_ARN_GEMINI\"]"
fi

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
    }
  ]
}"

aws iam put-role-policy \
  --role-name $IAM_ROLE_NAME \
  --policy-name reel-pipeline-lambda-policy \
  --policy-document "$CUSTOM_POLICY"

echo "   ✅ IAM Policy updated."
echo ""

# 3. Update outputs.env
echo "💾 Updating outputs.env..."
# Remove existing SECRET_NAME_GEMINI if present
grep -v "SECRET_NAME_GEMINI" outputs.env > outputs.env.tmp && mv outputs.env.tmp outputs.env
echo "export SECRET_NAME_GEMINI=\"$SECRET_NAME_GEMINI\"" >> outputs.env

echo "   ✅ outputs.env updated."
echo ""
echo "🎉 Done! You can now deploy the Lambda functions."
