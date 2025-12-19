#!/bin/bash
set -e

ROLE_NAME="youtube-uploader-lambda-role"
POLICY_NAME="youtube-uploader-policy"
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
REGION="us-east-1"

echo "🛡️  Setting up IAM Role: $ROLE_NAME"

# 1. Create Trust Policy
cat > /tmp/trust-policy.json <<EOF
{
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
}
EOF

# 2. Create Role (if not exists)
if aws iam get-role --role-name $ROLE_NAME >/dev/null 2>&1; then
    echo "   Role exists."
else
    echo "   Creating role..."
    aws iam create-role --role-name $ROLE_NAME --assume-role-policy-document file:///tmp/trust-policy.json
fi

# 3. Create Permissions Policy
# Needs S3 Read (video), Secrets Manager (cookies), DynamoDB (status)
cat > /tmp/permissions-policy.json <<EOF
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "logs:CreateLogGroup",
                "logs:CreateLogStream",
                "logs:PutLogEvents"
            ],
            "Resource": "arn:aws:logs:*:*:*"
        },
        {
            "Effect": "Allow",
            "Action": [
                "s3:GetObject"
            ],
            "Resource": "arn:aws:s3:::instagram-reel-pipeline-a60ad994/*"
        },
        {
            "Effect": "Allow",
            "Action": [
                "secretsmanager:GetSecretValue"
            ],
            "Resource": [
                "arn:aws:secretsmanager:${REGION}:${ACCOUNT_ID}:secret:youtube-channel-1-cookies-*",
                "arn:aws:secretsmanager:${REGION}:${ACCOUNT_ID}:secret:youtube-channel-2-cookies-*"
            ]
        },
        {
            "Effect": "Allow",
            "Action": [
                "dynamodb:GetItem",
                "dynamodb:UpdateItem"
            ],
            "Resource": "arn:aws:dynamodb:${REGION}:${ACCOUNT_ID}:table/ReelGenerationJobs"
        }
    ]
}
EOF

# 4. Attach Policy
echo "   Attaching permissions..."
aws iam put-role-policy \
    --role-name $ROLE_NAME \
    --policy-name $POLICY_NAME \
    --policy-document file:///tmp/permissions-policy.json

echo "✅ IAM Role setup complete! Role ARN: arn:aws:iam::${ACCOUNT_ID}:role/${ROLE_NAME}"
