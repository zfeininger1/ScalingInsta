#!/bin/bash

set -e

echo "=========================================="
echo "EventBridge Daily Automation Setup"
echo "=========================================="
echo ""
echo "This script will create an EventBridge rule to automatically"
echo "trigger the Instagram Reel generation pipeline daily at 11:00 AM EST."
echo ""

# Get AWS account ID
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
REGION="us-east-1"
FUNCTION_NAME="instagram-reel-script-generator"
RULE_NAME="instagram-reel-daily-trigger"

echo "📋 Configuration:"
echo "  Account ID: $ACCOUNT_ID"
echo "  Region: $REGION"
echo "  Lambda Function: $FUNCTION_NAME"
echo "  EventBridge Rule: $RULE_NAME"
echo "  Schedule: Daily at 11:15 AM EST (4:15 PM UTC)"
echo "  Payload: {\"template_type\": \"facts\"}"
echo ""

# Step 1: Create EventBridge Rule
echo "Step 1/4: Creating EventBridge rule..."
aws events put-rule \
  --name $RULE_NAME \
  --description "Triggers Instagram Reel generation pipeline daily at 11:15 AM EST" \
  --schedule-expression "cron(15 16 * * ? *)" \
  --state ENABLED \
  --region $REGION

echo "✅ EventBridge rule created"
echo ""

# Step 2: Add Lambda target to the rule
echo "Step 2/4: Adding Lambda function as target..."
LAMBDA_ARN="arn:aws:lambda:$REGION:$ACCOUNT_ID:function:$FUNCTION_NAME"

# Create temporary JSON file for targets (avoids escaping issues)
cat > /tmp/eventbridge-targets.json << EOF
[
  {
    "Id": "1",
    "Arn": "$LAMBDA_ARN",
    "Input": "{\"template_type\": \"facts\"}"
  }
]
EOF

aws events put-targets \
  --rule $RULE_NAME \
  --targets file:///tmp/eventbridge-targets.json \
  --region $REGION

rm /tmp/eventbridge-targets.json

echo "✅ Lambda target added to rule"
echo ""

# Step 3: Grant EventBridge permission to invoke Lambda
echo "Step 3/4: Granting EventBridge permission to invoke Lambda..."
RULE_ARN="arn:aws:events:$REGION:$ACCOUNT_ID:rule/$RULE_NAME"

aws lambda add-permission \
  --function-name $FUNCTION_NAME \
  --statement-id AllowEventBridgeDailyTrigger \
  --action lambda:InvokeFunction \
  --principal events.amazonaws.com \
  --source-arn $RULE_ARN \
  --region $REGION \
  2>/dev/null || echo "⚠️  Permission already exists (this is OK)"

echo "✅ Permissions configured"
echo ""

# Step 4: Verify setup
echo "Step 4/4: Verifying setup..."
echo ""

echo "📊 EventBridge Rule Details:"
aws events describe-rule \
  --name $RULE_NAME \
  --region $REGION \
  --output json | jq '{Name, Description, ScheduleExpression, State}'

echo ""
echo "🎯 Rule Targets:"
aws events list-targets-by-rule \
  --rule $RULE_NAME \
  --region $REGION \
  --output json | jq '.Targets[] | {Id, Arn, Input}'

echo ""
echo "=========================================="
echo "✅ Automation Setup Complete!"
echo "=========================================="
echo ""
echo "📅 Next Scheduled Execution:"
echo "   Daily at 11:00 AM EST (4:00 PM UTC)"
echo ""
echo "🔍 To monitor executions:"
echo "   aws logs tail /aws/lambda/$FUNCTION_NAME --follow"
echo ""
echo "⏸️  To disable automation:"
echo "   aws events disable-rule --name $RULE_NAME --region $REGION"
echo ""
echo "▶️  To re-enable automation:"
echo "   aws events enable-rule --name $RULE_NAME --region $REGION"
echo ""
echo "🗑️  To delete automation:"
echo "   aws events remove-targets --rule $RULE_NAME --ids 1 --region $REGION"
echo "   aws lambda remove-permission --function-name $FUNCTION_NAME --statement-id AllowEventBridgeDailyTrigger --region $REGION"
echo "   aws events delete-rule --name $RULE_NAME --region $REGION"
echo ""
