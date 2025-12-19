# Testing Guide

Quick reference for testing the AWS Instagram Reel Generation Pipeline.

---

## 🚀 Full Pipeline Test

### Run Single Video Generation
```bash
./test_events/invoke_script_gen.sh
```

**Expected Timeline:**
- Script: ~30 seconds
- Audio: ~10 seconds (triggered automatically)
- Video: ~3-5 minutes (triggered automatically)
- **Total: 4-6 minutes**

---

## 📊 Monitor Progress

### Watch All Stages (in separate terminals)
```bash
# Terminal 1: Script generator
aws logs tail /aws/lambda/instagram-reel-script-generator --follow

# Terminal 2: Audio generator  
aws logs tail /aws/lambda/instagram-reel-audio-generator --follow

# Terminal 3: Video assembler
aws logs tail /aws/lambda/instagram-reel-video-assembler --follow
```

---

## ✅ Verify Results

### Check Latest Video
```bash
aws s3 ls s3://instagram-reel-pipeline-a60ad994/output_reels/ --recursive | sort | tail -1
```

### Download Video
```bash
# Get latest video filename
LATEST=$(aws s3 ls s3://instagram-reel-pipeline-a60ad994/output_reels/ --recursive | sort | tail -1 | awk '{print $NF}')

# Download it
aws s3 cp s3://instagram-reel-pipeline-a60ad994/$LATEST ./test_video.mp4
```

### Check Job Status
```bash
# Replace JOB_ID with actual (e.g., job_20251205_042808)
aws dynamodb get-item \
  --table-name ReelGenerationJobs \
  --key '{"JobId": {"S": "JOB_ID"}}' \
  --output json | jq -r '.Item.Status.S'
```

**Expected:** `VideoGenerated`

---

## 🔍 Troubleshooting

### Check for Errors
```bash
# Script generator errors
aws logs filter-log-events \
  --log-group-name /aws/lambda/instagram-reel-script-generator \
  --start-time $(($(date +%s) - 600))000 \
  --query 'events[*].message' --output text | grep -i error

# Audio generator errors
aws logs filter-log-events \
  --log-group-name /aws/lambda/instagram-reel-audio-generator \
  --start-time $(($(date +%s) - 600))000 \
  --query 'events[*].message' --output text | grep -i error

# Video assembler errors
aws logs filter-log-events \
  --log-group-name /aws/lambda/instagram-reel-video-assembler \
  --start-time $(($(date +%s) - 600))000 \
  --query 'events[*].message' --output text | grep -i error
```

### Verify Triggers
```bash
# Check if audio was triggered
aws logs filter-log-events \
  --log-group-name /aws/lambda/instagram-reel-script-generator \
  --start-time $(($(date +%s) - 600))000 \
  --query 'events[*].message' --output text | grep "Triggering audio"

# Check if video was triggered  
aws logs filter-log-events \
  --log-group-name /aws/lambda/instagram-reel-audio-generator \
  --start-time $(($(date +%s) - 600))000 \
  --query 'events[*].message' --output text | grep "Triggering video"
```

---

## 🎬 Video Quality Checks

### Download and Review
```bash
# Download latest video
aws s3 cp s3://instagram-reel-pipeline-a60ad994/output_reels/$(aws s3 ls s3://instagram-reel-pipeline-a60ad994/output_reels/ --recursive | sort | tail -1 | awk '{print $NF}') ./review.mp4

# Open in QuickTime/VLC
open review.mp4
```

### Verify:
- ✅ Resolution: 1080x1920 (vertical)
- ✅ Duration: 15-30 seconds
- ✅ Text overlays visible and readable
- ✅ No emojis in text
- ✅ Background music audible but not overpowering
- ✅ Minecraft background present
- ✅ Audio synced with video

---

## 🔄 Redeploy Pipeline

### Update Lambda Code
```bash
cd infrastructure
./deploy_lambdas.sh
cd ..
```

### Clean Docker Cache (saves ~7GB)
```bash
docker system prune -a --volumes
```

---

## 📈 Performance Testing

### Check Lambda Duration
```bash
aws logs filter-log-events \
  --log-group-name /aws/lambda/instagram-reel-video-assembler \
  --start-time $(($(date +%s) - 3600))000 \
  --query 'events[*].message' --output text | grep "REPORT"
```

### Check Memory Usage
Look for "Max Memory Used" in REPORT lines.

---

## 🎯 Expected Success Indicators

1. **Script Generator**
   - Status: 200
   - S3 file: `scripts/script_TIMESTAMP_facts.txt`
   - DynamoDB: Status = `ScriptGenerated`
   - Log: "🎵 Triggering audio generation..."

2. **Audio Generator**
   - S3 file: `audio_files/audio_TIMESTAMP.mp3`
   - DynamoDB: Status = `AudioGenerated`
   - Log: "🎬 Triggering video assembly..."

3. **Video Assembler**
   - S3 file: `output_reels/reel_TIMESTAMP.mp4`
   - DynamoDB: Status = `VideoGenerated`
   - Log: "✅ Job Complete!"
   - File size: 12-15 MB

---

## 🚨 Common Issues

| Issue | Cause | Fix |
|-------|-------|-----|
| No audio file | ElevenLabs API issue | Check API key in Secrets Manager |
| No video file | Video timeout | Check logs for errors, increase timeout if needed |
| "Broken pipe" error | Read-only filesystem | Ensure TMPDIR set to /tmp (already fixed) |
| "No module" error | Missing dependency | Redeploy Lambda |
| Script too long | OpenAI generating too much | Check max_tokens=150 in code |

---

## 💰 Cost Monitoring

### Check Lambda Costs
```bash
# View recent invocations
aws cloudwatch get-metric-statistics \
  --namespace AWS/Lambda \
  --metric-name Invocations \
  --dimensions Name=FunctionName,Value=instagram-reel-video-assembler \
  --start-time $(date -u -d '1 day ago' +%Y-%m-%dT%H:%M:%S) \
  --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
  --period 3600 \
  --statistics Sum
```

**Expected Cost Per Video**: ~$0.007

---

## 📝 Test Checklist

- [ ] Run `./test_events/invoke_script_gen.sh`
- [ ] Monitor logs in 3 terminals
- [ ] Wait 5-6 minutes for completion
- [ ] Check S3 for new video file
- [ ] Verify DynamoDB status = `VideoGenerated`
- [ ] Download and review video quality
- [ ] Confirm no emojis in script
- [ ] Verify 15-30 second duration
- [ ] Check text overlays are readable
- [ ] Confirm background music present

---

**Pipeline Status**: ✅ Fully Operational  
**Last Tested**: December 5, 2024
