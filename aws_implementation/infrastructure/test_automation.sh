#!/bin/bash

set -e

echo "=========================================="
echo "Test EventBridge Automation (Manual Trigger)"
echo "=========================================="
echo ""
echo "This script manually triggers the EventBridge rule to test"
echo "the automation without waiting for the scheduled time."
echo ""

REGION="us-east-1"
RULE_NAME="instagram-reel-daily-trigger"

echo "🔍 Checking if rule exists..."
if ! aws events describe-rule --name $RULE_NAME --region $REGION &>/dev/null; then
    echo "❌ Error: EventBridge rule '$RULE_NAME' not found."
    echo "   Please run ./automation_setup.sh first."
    exit 1
fi

echo "✅ Rule found: $RULE_NAME"
echo ""

echo "📋 Rule Configuration:"
aws events describe-rule \
  --name $RULE_NAME \
  --region $REGION \
  --output json | jq '{Name, Description, ScheduleExpression, State}'

echo ""
echo "🎯 Manually triggering the pipeline..."
echo ""

# Get the Lambda function ARN from the rule targets
LAMBDA_ARN=$(aws events list-targets-by-rule \
  --rule $RULE_NAME \
  --region $REGION \
  --query 'Targets[0].Arn' \
  --output text)

FUNCTION_NAME=$(echo $LAMBDA_ARN | awk -F: '{print $NF}')

echo "📤 Invoking Lambda: $FUNCTION_NAME"
echo "   Payload: {\"template_type\": \"facts\"}"
echo ""

# Invoke the Lambda function with the same payload EventBridge uses
aws lambda invoke \
  --function-name $FUNCTION_NAME \
  --region $REGION \
  --payload '{"template_type": "facts"}' \
  --cli-binary-format raw-in-base64-out \
  response.json

echo ""
echo "📥 Lambda Response:"
cat response.json | jq '.'
echo ""

echo "=========================================="
echo "✅ Test Trigger Complete!"
echo "=========================================="
echo ""
echo "The pipeline is now running. It will take 6-8 minutes to complete."
echo ""
echo "🔍 Monitor the pipeline:"
echo "   # Script Generator logs:"
echo "   aws logs tail /aws/lambda/instagram-reel-script-generator --follow"
echo ""
echo "   # Audio Generator logs:"
echo "   aws logs tail /aws/lambda/instagram-reel-audio-generator --follow"
echo ""
echo "   # Video Assembler logs:"
echo "   aws logs tail /aws/lambda/instagram-reel-video-assembler --follow"
echo ""
echo "📊 Check DynamoDB for job status:"
echo "   aws dynamodb scan --table-name ReelGenerationJobs --region $REGION | jq '.Items[-1]'"
echo ""
echo "📦 Check S3 for output videos:"
echo "   aws s3 ls s3://instagram-reel-pipeline-a60ad994/output_reels/ --region $REGION | tail -5"
echo ""
