# Daily Automation Guide

Complete guide for the EventBridge-based daily automation of the Instagram Reel generation pipeline.

## Overview

The pipeline is automated using **AWS EventBridge** (CloudWatch Events) to trigger the script generator Lambda function daily at **11:00 AM EST**.

### Architecture

```mermaid
graph TD
    EB[EventBridge Rule<br/>Daily at 11:00 AM EST] -->|Invoke| SG[Script Generator Lambda]
    SG -->|Save script| S3_Script[(S3: scripts/)]
    SG -->|Update job| DDB[(DynamoDB)]
    SG -->|Trigger async| AG[Audio Generator Lambda]
    AG -->|Save audio| S3_Audio[(S3: audio_files/)]
    AG -->|Trigger async| VG[Video Assembler Lambda]
    VG -->|Save videos| S3_Video[(S3: output_reels/)]
    
    style EB fill:#ff9900
    style SG fill:#a8daff
    style AG fill:#a8daff
    style VG fill:#a8daff
    style S3_Script fill:#ffe6cc
    style S3_Audio fill:#ffe6cc
    style S3_Video fill:#ffe6cc
    style DDB fill:#d4edda
```

## Setup

### Initial Deployment

Run the automation setup script to create the EventBridge rule and configure permissions:

```bash
cd infrastructure
./automation_setup.sh
```

**What this does**:
1. Creates EventBridge rule `instagram-reel-daily-trigger`
2. Sets schedule to `cron(0 16 * * ? *)` (11:00 AM EST / 4:00 PM UTC)
3. Configures Lambda target with payload `{"template_type": "facts"}`
4. Grants EventBridge permission to invoke the Lambda
5. Verifies the setup

**Expected output**:
```
✅ Automation Setup Complete!

📅 Next Scheduled Execution:
   Daily at 11:00 AM EST (4:00 PM UTC)
```

### Testing the Automation

Before waiting for the scheduled time, test the automation manually:

```bash
./test_automation.sh
```

This will:
- Verify the EventBridge rule exists
- Manually invoke the Lambda with the same payload
- Start the full pipeline (takes 6-8 minutes)

**Monitor the execution**:
```bash
# Watch script generator logs
aws logs tail /aws/lambda/instagram-reel-script-generator --follow

# Watch video assembler logs (long-running)
aws logs tail /aws/lambda/instagram-reel-video-assembler --follow
```

## Managing the Automation

### Check Current Status

**View rule configuration**:
```bash
aws events describe-rule \
  --name instagram-reel-daily-trigger \
  --region us-east-1
```

**Check if rule is enabled**:
```bash
aws events describe-rule \
  --name instagram-reel-daily-trigger \
  --region us-east-1 \
  --query 'State' \
  --output text
```

**List recent invocations**:
```bash
aws cloudwatch get-metric-statistics \
  --namespace AWS/Events \
  --metric-name Invocations \
  --dimensions Name=RuleName,Value=instagram-reel-daily-trigger \
  --start-time $(date -u -d '7 days ago' +%Y-%m-%dT%H:%M:%S) \
  --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
  --period 86400 \
  --statistics Sum \
  --region us-east-1
```

### Disable Automation

To temporarily stop the daily automation:

```bash
aws events disable-rule \
  --name instagram-reel-daily-trigger \
  --region us-east-1
```

The rule remains configured but won't trigger until re-enabled.

### Re-enable Automation

```bash
aws events enable-rule \
  --name instagram-reel-daily-trigger \
  --region us-east-1
```

### Modify Schedule

To change the execution time, update the cron expression:

```bash
# Example: Change to 9:00 AM EST (2:00 PM UTC)
aws events put-rule \
  --name instagram-reel-daily-trigger \
  --schedule-expression "cron(0 14 * * ? *)" \
  --region us-east-1
```

**Common schedule examples**:
- 9:00 AM EST: `cron(0 14 * * ? *)`
- 10:00 AM EST: `cron(0 15 * * ? *)`
- 11:00 AM EST: `cron(0 16 * * ? *)`
- 12:00 PM EST: `cron(0 17 * * ? *)`
- 2:00 PM EST: `cron(0 19 * * ? *)`

**Note**: EST is UTC-5. Add 5 hours to EST time to get UTC hour for cron.

### Delete Automation

To completely remove the automation:

```bash
# Remove Lambda target
aws events remove-targets \
  --rule instagram-reel-daily-trigger \
  --ids 1 \
  --region us-east-1

# Remove Lambda permission
aws lambda remove-permission \
  --function-name instagram-reel-script-generator \
  --statement-id AllowEventBridgeDailyTrigger \
  --region us-east-1

# Delete EventBridge rule
aws events delete-rule \
  --name instagram-reel-daily-trigger \
  --region us-east-1
```

## Monitoring

### CloudWatch Logs

EventBridge invocations are logged in CloudWatch. Monitor the pipeline:

```bash
# Script Generator (first stage)
aws logs tail /aws/lambda/instagram-reel-script-generator --follow

# Audio Generator (second stage)
aws logs tail /aws/lambda/instagram-reel-audio-generator --follow

# Video Assembler (final stage, takes 5-7 minutes)
aws logs tail /aws/lambda/instagram-reel-video-assembler --follow
```

### DynamoDB Job Tracking

Check the status of recent jobs:

```bash
# Get most recent job
aws dynamodb scan \
  --table-name ReelGenerationJobs \
  --region us-east-1 \
  --limit 1 \
  --scan-index-forward false \
  | jq '.Items[0]'
```

**Job statuses**:
- `ScriptGenerated` - Script created, audio generation in progress
- `AudioGenerated` - Audio created, video assembly in progress
- `VideoGenerated` - Complete! Videos in S3
- `VideoGenerationFailed` - Error occurred

### S3 Output Files

List recently generated videos:

```bash
aws s3 ls s3://instagram-reel-pipeline-a60ad994/output_reels/ \
  --recursive \
  --region us-east-1 \
  | sort | tail -10
```

Download a video:

```bash
aws s3 cp s3://instagram-reel-pipeline-a60ad994/output_reels/reel_TIMESTAMP_minecraft.mp4 ./
```

### CloudWatch Metrics

View EventBridge rule metrics in CloudWatch:

**Console**: CloudWatch → Metrics → AWS/Events → RuleName
- `Invocations` - Number of times rule triggered
- `FailedInvocations` - Failed triggers
- `TriggeredRules` - Successful triggers

## Troubleshooting

### Rule Not Triggering

**Check if rule is enabled**:
```bash
aws events describe-rule --name instagram-reel-daily-trigger --region us-east-1 --query 'State'
```

If disabled, enable it:
```bash
aws events enable-rule --name instagram-reel-daily-trigger --region us-east-1
```

**Verify schedule expression**:
```bash
aws events describe-rule --name instagram-reel-daily-trigger --region us-east-1 --query 'ScheduleExpression'
```

Should be: `cron(0 16 * * ? *)` for 11:00 AM EST

### Lambda Not Being Invoked

**Check if Lambda target is configured**:
```bash
aws events list-targets-by-rule --rule instagram-reel-daily-trigger --region us-east-1
```

**Check Lambda permissions**:
```bash
aws lambda get-policy --function-name instagram-reel-script-generator --region us-east-1
```

Should include a statement with `events.amazonaws.com` as principal.

**Re-add permission if missing**:
```bash
aws lambda add-permission \
  --function-name instagram-reel-script-generator \
  --statement-id AllowEventBridgeDailyTrigger \
  --action lambda:InvokeFunction \
  --principal events.amazonaws.com \
  --source-arn arn:aws:events:us-east-1:ACCOUNT_ID:rule/instagram-reel-daily-trigger \
  --region us-east-1
```

### Pipeline Failing

**Check Lambda logs for errors**:
```bash
aws logs tail /aws/lambda/instagram-reel-script-generator --since 1h
```

**Check DynamoDB for error messages**:
```bash
aws dynamodb scan --table-name ReelGenerationJobs --region us-east-1 \
  | jq '.Items[] | select(.Status.S == "VideoGenerationFailed")'
```

**Common issues**:
1. **OpenAI API quota exceeded** - Check OpenAI account limits
2. **ElevenLabs API quota exceeded** - Check ElevenLabs account limits
3. **Lambda timeout** - Video assembler times out (increase timeout if needed)
4. **S3 storage full** - Check S3 bucket capacity

### Testing Without Triggering Full Pipeline

To test just the EventBridge→Lambda connection without running the full pipeline:

```bash
# Invoke Lambda synchronously to see immediate response
aws lambda invoke \
  --function-name instagram-reel-script-generator \
  --region us-east-1 \
  --payload '{"template_type": "facts"}' \
  --cli-binary-format raw-in-base64-out \
  response.json

# Check response
cat response.json
```

## Cost Tracking

### EventBridge Costs

- First 1,000,000 events/month: **FREE**
- Daily automation: ~30 events/month
- **Cost: $0.00/month**

### Pipeline Costs (per execution)

| Service | Cost per Execution |
|---------|-------------------|
| EventBridge | $0.00 |
| Lambda (Script Generator) | $0.000001 |
| Lambda (Audio Generator) | $0.000001 |
| Lambda (Video Assembler) | $0.004 |
| OpenAI API | $0.00015 |
| ElevenLabs API | $0.003 |
| S3 Storage | $0.0003/month |
| DynamoDB | $0.000001 |
| **Total per day** | **~$0.007** |

**Monthly cost (30 executions)**: ~$0.21  
**Annual cost (365 executions)**: ~$2.56

**Note**: S3 storage grows over time. With 2 videos per day at ~10 MB each:
- Daily storage growth: ~20 MB
- Monthly storage growth: ~600 MB
- Annual storage growth: ~7.3 GB (~$0.17/month in S3 costs by year end)

## Best Practices

### Regular Monitoring

Set up CloudWatch alarms for:
1. Failed EventBridge invocations
2. Lambda errors
3. DynamoDB items with `Status = "Failed"`

### Backup Strategy

Consider setting up S3 lifecycle policies to:
- Archive videos to Glacier after 30 days
- Delete videos older than 1 year
- Or copy to a different S3 bucket for long-term storage

### API Quota Management

Monitor your API usage:
- **OpenAI**: Check usage at https://platform.openai.com/usage
- **ElevenLabs**: Check quota at https://elevenlabs.io/app/usage

Set up alerts if approaching limits.

## Additional Resources

- [EventBridge Documentation](https://docs.aws.amazon.com/eventbridge/)
- [EventBridge Cron Expressions](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-create-rule-schedule.html#eb-cron-expressions)
- [Lambda Resource-Based Policies](https://docs.aws.amazon.com/lambda/latest/dg/access-control-resource-based.html)
- [CloudWatch Logs Insights](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/AnalyzingLogData.html)

## Quick Reference

**Setup automation**:
```bash
./infrastructure/automation_setup.sh
```

**Test automation**:
```bash
./infrastructure/test_automation.sh
```

**Disable automation**:
```bash
aws events disable-rule --name instagram-reel-daily-trigger --region us-east-1
```

**Enable automation**:
```bash
aws events enable-rule --name instagram-reel-daily-trigger --region us-east-1
```

**Monitor logs**:
```bash
aws logs tail /aws/lambda/instagram-reel-script-generator --follow
```

**Check recent videos**:
```bash
aws s3 ls s3://instagram-reel-pipeline-a60ad994/output_reels/ | tail -10
```
