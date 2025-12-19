# AWS Implementation Plan - Instagram Reel Automation

## Architecture Overview

### Recommended AWS Services

1. **AWS Lambda** - Script generation, audio generation, video assembly
2. **Amazon S3** - Storage for scripts, audio, videos, backgrounds
3. **Amazon DynamoDB** - Metadata tracking (job status, file references)
4. **Amazon EventBridge** - Scheduled automation triggers
5. **AWS Step Functions** - Orchestrate the pipeline workflow
6. **Amazon SNS** - Notifications on completion/errors
7. **AWS Secrets Manager** - Store ElevenLabs API key

### Architecture Benefits
- **Serverless**: No hardware management, pay per execution
- **Scalable**: Generate multiple videos in parallel
- **Cost-effective**: Only pay when processing (estimated $1-5/month for 50 videos)
- **Automated**: Schedule daily/weekly generation

## Step-by-Step Implementation Plan

### Phase 1: AWS Setup (30 minutes)

#### Step 1.1: Create S3 Buckets
```bash
# Create main bucket for all assets
aws s3 mb s3://instagram-reel-pipeline

# Create folder structure
aws s3api put-object --bucket instagram-reel-pipeline --key scripts/
aws s3api put-object --bucket instagram-reel-pipeline --key audio_files/
aws s3api put-object --bucket instagram-reel-pipeline --key backgrounds/
aws s3api put-object --bucket instagram-reel-pipeline --key output_reels/
aws s3api put-object --bucket instagram-reel-pipeline --key assets/music/
```

#### Step 1.2: Upload Background Assets
```bash
# Upload background videos and music
aws s3 cp backgrounds/ s3://instagram-reel-pipeline/backgrounds/ --recursive
aws s3 cp assets/music/ s3://instagram-reel-pipeline/assets/music/ --recursive
```

#### Step 1.3: Create DynamoDB Table
```bash
aws dynamodb create-table \
  --table-name ReelGenerationJobs \
  --attribute-definitions \
    AttributeName=JobId,AttributeType=S \
    AttributeName=CreatedAt,AttributeType=N \
  --key-schema \
    AttributeName=JobId,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST \
  --global-secondary-indexes \
    IndexName=CreatedAtIndex,KeySchema=["{AttributeName=CreatedAt,KeyType=HASH}"],Projection="{ProjectionType=ALL}"
```

#### Step 1.4: Store ElevenLabs API Key
```bash
aws secretsmanager create-secret \
  --name elevenlabs-api-key \
  --secret-string '{"api_key":"sk_915fa319653cc7cd8176292eb800ec27a936743ca1ff5241"}'
```

### Phase 2: Lambda Functions (2 hours)

#### Lambda 1: Script Generator
**Purpose**: Generate animal fact scripts
**Runtime**: Python 3.10
**Memory**: 256 MB
**Timeout**: 30 seconds

**Files to create**:
- `infrastructure/lambda/script_generator/lambda_function.py`
- `infrastructure/lambda/script_generator/requirements.txt`

**Functionality**:
- Use existing `src/script_generator.py` logic
- Generate script text
- Upload to S3 `scripts/animal_X_<name>.txt`
- Update DynamoDB with script location

#### Lambda 2: Audio Generator
**Purpose**: Convert scripts to audio via ElevenLabs
**Runtime**: Python 3.10
**Memory**: 512 MB
**Timeout**: 120 seconds

**Files to create**:
- `infrastructure/lambda/audio_generator/lambda_function.py`
- `infrastructure/lambda/audio_generator/requirements.txt`

**Functionality**:
- Read script from S3
- Call ElevenLabs API
- Upload MP3 to S3 `audio_files/`
- Update DynamoDB with audio location

#### Lambda 3: Video Assembler
**Purpose**: Combine all assets into final video
**Runtime**: Python 3.10 with FFmpeg layer
**Memory**: 3008 MB (maximum)
**Timeout**: 900 seconds (15 minutes)
**Ephemeral Storage**: 10 GB

**Files to create**:
- `infrastructure/lambda/video_assembler/lambda_function.py`
- `infrastructure/lambda/video_assembler/requirements.txt`

**Functionality**:
- Download script, audio, background from S3
- Use `src/video_assembler.py` logic
- Create video in `/tmp`
- Upload to S3 `output_reels/`
- Update DynamoDB with completion status

**Challenge**: MoviePy + FFmpeg in Lambda
**Solution**: Use AWS Lambda Layer with FFmpeg pre-compiled

### Phase 3: Step Functions Orchestration (1 hour)

#### Step Function Workflow
```json
{
  "Comment": "Instagram Reel Generation Pipeline",
  "StartAt": "GenerateScript",
  "States": {
    "GenerateScript": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:REGION:ACCOUNT:function:script-generator",
      "Next": "GenerateAudio"
    },
    "GenerateAudio": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:REGION:ACCOUNT:function:audio-generator",
      "Next": "AssembleVideo"
    },
    "AssembleVideo": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:REGION:ACCOUNT:function:video-assembler",
      "Next": "NotifySuccess"
    },
    "NotifySuccess": {
      "Type": "Task",
      "Resource": "arn:aws:states:::sns:publish",
      "Parameters": {
        "TopicArn": "arn:aws:sns:REGION:ACCOUNT:reel-generation-complete",
        "Message.$": "$.output"
      },
      "End": true
    }
  }
}
```

### Phase 4: Automation & Scheduling (30 minutes)

#### EventBridge Rule (Daily at 9 AM)
```bash
aws events put-rule \
  --name daily-reel-generation \
  --schedule-expression "cron(0 9 * * ? *)"

aws events put-targets \
  --rule daily-reel-generation \
  --targets "Id"="1","Arn"="arn:aws:states:REGION:ACCOUNT:stateMachine:reel-pipeline"
```

### Phase 5: Monitoring & Notifications (30 minutes)

#### SNS Topic for Notifications
```bash
aws sns create-topic --name reel-generation-complete
aws sns subscribe \
  --topic-arn arn:aws:sns:REGION:ACCOUNT:reel-generation-complete \
  --protocol email \
  --notification-endpoint your-email@example.com
```

#### CloudWatch Dashboards
- Lambda execution metrics
- S3 storage usage
- DynamoDB read/write capacity
- Step Function execution status

## Implementation Order

### Week 1: Core Infrastructure
- [ ] Day 1: Set up S3 buckets and upload assets
- [ ] Day 2: Create DynamoDB table and store secrets
- [ ] Day 3: Build Script Generator Lambda
- [ ] Day 4: Build Audio Generator Lambda
- [ ] Day 5: Test script + audio generation end-to-end

### Week 2: Video Processing
- [ ] Day 6: Research FFmpeg Lambda Layer
- [ ] Day 7: Build Video Assembler Lambda (no MoviePy initially)
- [ ] Day 8: Test video assembly with simple overlays
- [ ] Day 9: Integrate MoviePy or alternative solution
- [ ] Day 10: End-to-end video test

### Week 3: Orchestration & Automation
- [ ] Day 11: Create Step Functions workflow
- [ ] Day 12: Set up EventBridge scheduling
- [ ] Day 13: Configure SNS notifications
- [ ] Day 14: CloudWatch monitoring setup
- [ ] Day 15: Full production test

## Cost Estimate (Monthly)

### AWS Service Costs
- **Lambda**: ~$2-3 (100 executions/month)
- **S3**: ~$1-2 (50 GB storage + transfers)
- **DynamoDB**: ~$0.50 (low read/write)
- **Step Functions**: ~$0.25 (100 executions)
- **CloudWatch**: ~$0.50 (logs + metrics)

**Total AWS**: ~$5/month

### External Costs
- **ElevenLabs**: ~$11/month (50,000 characters)

**Total Monthly**: ~$16/month for automated generation

## Alternative Approaches

### Option 1: EC2 Instead of Lambda (for video processing)
**Pros**: 
- Full control over environment
- No 15-minute timeout
- Easier to use MoviePy

**Cons**:
- More expensive (~$10-20/month for t3.small)
- Need to manage server
- Not truly serverless

### Option 2: AWS Batch for Video Processing
**Pros**:
- Better for long-running jobs
- Can use Docker containers
- More control

**Cons**:
- More complex setup
- Slightly higher cost

### Option 3: ECS Fargate (Recommended for Video)
**Pros**:
- Serverless containers
- No timeout limits
- Can package FFmpeg + MoviePy easily
- Only pay when running

**Cons**:
- Slightly more complex than Lambda
- Need to create Docker image

## Recommended Hybrid Architecture

```
1. Lambda → Script Generation (fast, simple)
2. Lambda → Audio Generation (fast, simple)
3. ECS Fargate → Video Assembly (complex, needs FFmpeg/MoviePy)
4. Step Functions → Orchestrate all three
```

## Next Steps

1. **Review this plan** - Which approach do you prefer?
2. **Choose video processing method** - Lambda + Layer, EC2, or ECS Fargate?
3. **Start with Phase 1** - Set up S3 and DynamoDB first
4. **Iterate** - Build one Lambda at a time, test thoroughly

## Files to Create

```
infrastructure/
├── aws_implementation_plan.md (this file)
├── terraform/
│   ├── main.tf (S3, DynamoDB, IAM)
│   ├── lambda.tf (Lambda functions)
│   ├── stepfunctions.tf (Orchestration)
│   └── variables.tf
├── lambda/
│   ├── script_generator/
│   │   ├── lambda_function.py
│   │   └── requirements.txt
│   ├── audio_generator/
│   │   ├── lambda_function.py
│   │   └── requirements.txt
│   └── video_assembler/
│       ├── lambda_function.py
│       ├── requirements.txt
│       └── Dockerfile (if using Fargate)
└── monitoring/
    └── cloudwatch_dashboard.json
```
