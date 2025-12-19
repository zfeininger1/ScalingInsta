#!/bin/bash

# AWS Infrastructure Deployment Script for Instagram Reel Pipeline
# This script creates the serverless infrastructure using AWS CLI

set -e  # Exit on error

echo "=========================================="
echo "AWS Instagram Reel Pipeline Setup"
echo "=========================================="
echo ""

# Configuration
REGION="us-east-1"
BUCKET_SUFFIX=$(openssl rand -hex 4)
BUCKET_NAME="instagram-reel-pipeline-${BUCKET_SUFFIX}"
DYNAMO_TABLE="ReelGenerationJobs"
SECRET_NAME="elevenlabs-api-key-${BUCKET_SUFFIX}"
SNS_TOPIC="reel-generation-complete"
IAM_ROLE_NAME="reel-pipeline-lambda-role"
EMAIL="zfeininger@gmail.com"
ELEVENLABS_API_KEY="sk_915fa319653cc7cd8176292eb800ec27a936743ca1ff5241"

echo "📋 Configuration:"
echo "   Region: $REGION"
echo "   S3 Bucket: $BUCKET_NAME"
echo "   DynamoDB Table: $DYNAMO_TABLE"
echo "   Email: $EMAIL"
echo ""

# 1. Create S3 Bucket
echo "📦 Step 1: Creating S3 bucket..."
aws s3 mb s3://$BUCKET_NAME --region $REGION

# Create folder structure
echo "   Creating folder structure..."
aws s3api put-object --bucket $BUCKET_NAME --key scripts/ --region $REGION
aws s3api put-object --bucket $BUCKET_NAME --key audio_files/ --region $REGION
aws s3api put-object --bucket $BUCKET_NAME --key backgrounds/ --region $REGION
aws s3api put-object --bucket $BUCKET_NAME --key output_reels/ --region $REGION
aws s3api put-object --bucket $BUCKET_NAME --key assets/music/ --region $REGION

echo "   ✅ S3 bucket created: $BUCKET_NAME"
echo ""

# 2. Create DynamoDB Table
echo "🗄️  Step 2: Creating DynamoDB table..."
aws dynamodb create-table \
  --table-name $DYNAMO_TABLE \
  --attribute-definitions \
    AttributeName=JobId,AttributeType=S \
    AttributeName=CreatedAt,AttributeType=N \
  --key-schema \
    AttributeName=JobId,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST \
  --global-secondary-indexes \
    "[{
      \"IndexName\": \"CreatedAtIndex\",
      \"KeySchema\": [{\"AttributeName\":\"CreatedAt\",\"KeyType\":\"HASH\"}],
      \"Projection\":{\"ProjectionType\":\"ALL\"}
    }]" \
  --region $REGION

echo "   ✅ DynamoDB table created: $DYNAMO_TABLE"
echo ""

# 3. Store ElevenLabs API Key in Secrets Manager
echo "🔐 Step 3: Storing ElevenLabs API key in Secrets Manager..."
aws secretsmanager create-secret \
  --name $SECRET_NAME \
  --description "ElevenLabs API key for TTS generation" \
  --secret-string "{\"api_key\":\"$ELEVENLABS_API_KEY\"}" \
  --region $REGION

SECRET_ARN=$(aws secretsmanager describe-secret --secret-id $SECRET_NAME --region $REGION --query ARN --output text)
echo "   ✅ Secret created: $SECRET_NAME"
echo ""

# 4. Create SNS Topic
echo "📧 Step 4: Creating SNS topic for notifications..."
SNS_TOPIC_ARN=$(aws sns create-topic --name $SNS_TOPIC --region $REGION --query TopicArn --output text)

# Subscribe email
aws sns subscribe \
  --topic-arn $SNS_TOPIC_ARN \
  --protocol email \
  --notification-endpoint $EMAIL \
  --region $REGION

echo "   ✅ SNS topic created: $SNS_TOPIC"
echo "   📬 Email subscription sent to: $EMAIL"
echo "   ⚠️  Please check your email and confirm the subscription!"
echo ""

# 5. Create IAM Role for Lambda
echo "👤 Step 5: Creating IAM role for Lambda functions..."

# Create trust policy
TRUST_POLICY='{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "lambda.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}'

aws iam create-role \
  --role-name $IAM_ROLE_NAME \
  --assume-role-policy-document "$TRUST_POLICY"

# Attach basic execution policy
aws iam attach-role-policy \
  --role-name $IAM_ROLE_NAME \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole

# Create custom policy for S3, DynamoDB, and Secrets Manager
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
        \"arn:aws:s3:::$BUCKET_NAME\",
        \"arn:aws:s3:::$BUCKET_NAME/*\"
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
        \"arn:aws:dynamodb:$REGION:*:table/$DYNAMO_TABLE\",
        \"arn:aws:dynamodb:$REGION:*:table/$DYNAMO_TABLE/index/*\"
      ]
    },
    {
      \"Effect\": \"Allow\",
      \"Action\": [
        \"secretsmanager:GetSecretValue\"
      ],
      \"Resource\": \"$SECRET_ARN\"
    }
  ]
}"

aws iam put-role-policy \
  --role-name $IAM_ROLE_NAME \
  --policy-name reel-pipeline-lambda-policy \
  --policy-document "$CUSTOM_POLICY"

ROLE_ARN=$(aws iam get-role --role-name $IAM_ROLE_NAME --query Role.Arn --output text)
echo "   ✅ IAM role created: $IAM_ROLE_NAME"
echo ""

# Save outputs to a file
echo "💾 Saving configuration to outputs.env..."
cat > outputs.env <<EOF
# AWS Infrastructure Outputs
export S3_BUCKET_NAME="$BUCKET_NAME"
export DYNAMODB_TABLE_NAME="$DYNAMO_TABLE"
export SECRET_NAME="$SECRET_NAME"
export SNS_TOPIC_ARN="$SNS_TOPIC_ARN"
export LAMBDA_ROLE_ARN="$ROLE_ARN"
export AWS_REGION="$REGION"
EOF

echo "   ✅ Configuration saved to outputs.env"
echo ""

echo "=========================================="
echo "✅ Infrastructure Setup Complete!"
echo "=========================================="
echo ""
echo "📋 Created Resources:"
echo "   • S3 Bucket: $BUCKET_NAME"
echo "   • DynamoDB Table: $DYNAMO_TABLE"
echo "   • Secrets Manager: $SECRET_NAME"
echo "   • SNS Topic: $SNS_TOPIC_ARN"
echo "   • IAM Role: $ROLE_ARN"
echo ""
echo "📝 Next Steps:"
echo "   1. Confirm SNS email subscription"
echo "   2. Upload background videos to S3:"
echo "      aws s3 cp backgrounds/ s3://$BUCKET_NAME/backgrounds/ --recursive"
echo "   3. Upload existing scripts to S3:"
echo "      aws s3 cp scripts/ s3://$BUCKET_NAME/scripts/ --recursive"
echo "   4. Proceed to Lambda function creation"
echo ""
echo "💡 To use these values in other scripts, run:"
echo "   source outputs.env"
echo ""
