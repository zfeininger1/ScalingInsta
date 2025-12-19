# Video Assembly Pipeline - Implementation Plan

**Last Updated:** December 4, 2024  
**Status:** Ready for Implementation

---

## Executive Summary

Complete the automated Instagram Reel generation pipeline by integrating the video assembler Lambda. This will enable end-to-end automation: script generation → audio generation → video assembly, all triggered by a single command.

---

## Current State

### ✅ Working Components

1. **Script Generator Lambda** (`instagram-reel-script-generator`)
   - Technology: Python, OpenAI API (gpt-4o-mini)
   - Input: Trigger event (manual or scheduled)
   - Output: Script file in S3 `scripts/script_TIMESTAMP_facts.txt`
   - Status: ✅ Deployed and tested
   - Location: [lambda/script_generator/lambda_function.py](file:///Users/zacharyfeininger/Desktop/aws/ScalingInsta/infrastructure/lambda/script_generator/lambda_function.py)

2. **Audio Generator Lambda** (`instagram-reel-audio-generator`)
   - Technology: Python, ElevenLabs API (v0.2.27)
   - Input: `job_id`, `script_key` from script generator
   - Output: Audio file in S3 `audio_files/audio_TIMESTAMP.mp3`
   - Status: ✅ Deployed and tested
   - Location: [lambda/audio_generator/lambda_function.py](file:///Users/zacharyfeininger/Desktop/aws/ScalingInsta/infrastructure/lambda/audio_generator/lambda_function.py)

3. **Video Assembler Lambda** (`instagram-reel-video-assembler`)
   - Technology: Docker container, Python, FFmpeg, MoviePy
   - Input: `job_id`, `script_key`, `audio_key`
   - Output: Final video in S3 `output_reels/reel_TIMESTAMP.mp4`
   - Status: ⚠️ Deployed but NOT integrated into pipeline
   - Location: [lambda/video_assembler/lambda_function.py](file:///Users/zacharyfeininger/Desktop/aws/ScalingInsta/infrastructure/lambda/video_assembler/lambda_function.py)

4. **AWS Infrastructure**
   - S3 Bucket: `instagram-reel-pipeline-a60ad994`
   - DynamoDB Table: `ReelGenerationJobs`
   - IAM Role: `reel-pipeline-lambda-role`
   - Secrets: OpenAI API key, ElevenLabs API key

### 📂 S3 Bucket Structure
```
s3://instagram-reel-pipeline-a60ad994/
├── scripts/              # Generated scripts
├── audio_files/          # Generated audio
├── output_reels/         # Final videos (target)
├── backgrounds/          # Background videos
│   └── minecraft.mp4    # Primary background
└── assets/
    └── music/           # Background music
        └── background_music.mp3
```

### 🗄️ DynamoDB Schema
```javascript
{
  "JobId": "job_TIMESTAMP",
  "CreatedAt": 1234567890,
  "ScriptKey": "scripts/script_TIMESTAMP_facts.txt",
  "AudioKey": "audio_files/audio_TIMESTAMP.mp3",  // Added by audio gen
  "VideoKey": "output_reels/reel_TIMESTAMP.mp4",  // To be added by video gen
  "Animal": "lemur",
  "Status": "ScriptGenerated" | "AudioGenerated" | "VideoGenerated" | "Failed",
  "ErrorMessage": "...",  // If failed
  "UpdatedAt": 1234567890
}
```

---

## What Needs to Be Done

### 1. Update Audio Generator to Invoke Video Assembler

**File:** `infrastructure/lambda/audio_generator/lambda_function.py`

**Current behavior:**
- Generates audio
- Updates DynamoDB status to `AudioGenerated`
- **Stops**

**Required behavior:**
- Generate audio
- Update DynamoDB status to `AudioGenerated`
- **Invoke video assembler Lambda** (async) with `job_id`, `script_key`, `audio_key`

**Code change location:** After line 61 (DynamoDB update)

```python
# After updating DynamoDB
# Invoke video assembler Lambda
print(f"🎬 Triggering video assembly...")
lambda_client = boto3.client('lambda')
video_payload = {
    'job_id': job_id,
    'script_key': script_key,
    'audio_key': audio_key
}
lambda_client.invoke(
    FunctionName='instagram-reel-video-assembler',
    InvocationType='Event',  # Async invocation
    Payload=json.dumps(video_payload)
)
```

### 2. Update IAM Permissions (Already setup)

The IAM role already has Lambda invocation permissions from [update_lambda_permissions.sh](file:///Users/zacharyfeininger/Desktop/aws/ScalingInsta/infrastructure/update_lambda_permissions.sh). Verify it includes:

```json
{
  "Effect": "Allow",
  "Action": ["lambda:InvokeFunction"],
  "Resource": [
    "arn:aws:lambda:REGION:ACCOUNT:function:instagram-reel-video-assembler"
  ]
}
```

### 3. Verify Video Assembler Configuration

**File:** `infrastructure/lambda/video_assembler/lambda_function.py`

**Key points:**
- ✅ Expects: `job_id`, `script_key`, `audio_key`
- ✅ Downloads script, audio, background video, background music from S3
- ✅ Uses existing `video_assembler.py` (MoviePy) to create video
- ✅ Uploads final video to S3 `output_reels/`
- ✅ Updates DynamoDB status to `VideoGenerated`

**Configuration to verify:**
- Background video selection: Currently random from `backgrounds/`
- User wants: Specific video `backgrounds/minecraft.mp4`
- Background music: `assets/music/background_music.mp3`
- Dynamic text: Enabled by default

**Potential modification (optional):**
If user wants to ALWAYS use minecraft.mp4 instead of random selection, update line 83:

```python
# Instead of random selection
selected_bg_key = 'backgrounds/minecraft.mp4'
```

### 4. Docker Deployment Verification

The video assembler runs in a Docker container. **Current deployment status:**
- Dockerfile exists: [lambda/video_assembler/Dockerfile](file:///Users/zacharyfeininger/Desktop/aws/ScalingInsta/infrastructure/lambda/video_assembler/Dockerfile)
- ECR repository: Likely created during initial deployment
- Deployment script: [deploy_lambdas.sh](file:///Users/zacharyfeininger/Desktop/aws/ScalingInsta/infrastructure/deploy_lambdas.sh) (lines 99-150)

**Note:** Docker deployment requires Docker Desktop to be running.

---

## Implementation Steps

### Step 1: Update Audio Generator Code
```bash
# Edit the file
nano infrastructure/lambda/audio_generator/lambda_function.py

# Add the Lambda invocation code after DynamoDB update (around line 61)
```

### Step 2: Verify IAM Permissions
```bash
# Run if not already executed
chmod +x infrastructure/update_lambda_permissions.sh
./infrastructure/update_lambda_permissions.sh
```

### Step 3: (Optional) Configure Fixed Background Video
```bash
# Edit video assembler to use minecraft.mp4 always
nano infrastructure/lambda/video_assembler/lambda_function.py

# Change line 83 from random selection to:
# selected_bg_key = 'backgrounds/minecraft.mp4'
```

### Step 4: Deploy Updated Lambdas

**For audio generator (Python):**
```bash
cd infrastructure
./deploy_lambdas.sh
```

**For video assembler (Docker) - IF modified:**
```bash
# Ensure Docker Desktop is running
docker ps

# Deploy
cd infrastructure
./deploy_lambdas.sh
```

**Note:** The script will skip video assembler if Docker is not running.

### Step 5: Test Individual Components

**Test video assembler in isolation:**
```bash
# Create test event
cat > test_events/video_event.json << 'EOF'
{
  "job_id": "job_20241204_151734",
  "script_key": "scripts/script_20241204_151734_facts.txt",
  "audio_key": "audio_files/audio_20241204_152045.mp3"
}
EOF

# Invoke
aws lambda invoke \
  --function-name instagram-reel-video-assembler \
  --region us-east-1 \
  --payload file://test_events/video_event.json \
  --cli-binary-format raw-in-base64-out \
  video_response.json

# Check response
cat video_response.json
```

**Note:** Video assembly takes 2-5 minutes due to MoviePy processing.

### Step 6: Test Full Pipeline
```bash
# Run script generator
./test_events/invoke_script_gen.sh

# Monitor CloudWatch logs
aws logs tail /aws/lambda/instagram-reel-script-generator --follow
aws logs tail /aws/lambda/instagram-reel-audio-generator --follow
aws logs tail /aws/lambda/instagram-reel-video-assembler --follow
```

**Expected timeline:**
- Script generation: ~20-30 seconds
- Audio generation: ~8-10 seconds (async trigger + processing)
- Video assembly: ~2-5 minutes (async trigger + processing)

**Total:** ~3-6 minutes from start to final video

### Step 7: Verify Results

**Check S3:**
```bash
# List latest files
aws s3 ls s3://instagram-reel-pipeline-a60ad994/scripts/ --recursive | tail -5
aws s3 ls s3://instagram-reel-pipeline-a60ad994/audio_files/ --recursive | tail -5
aws s3 ls s3://instagram-reel-pipeline-a60ad994/output_reels/ --recursive | tail -5
```

**Check DynamoDB:**
```bash
# Get latest job (replace JOB_ID)
aws dynamodb get-item \
  --table-name ReelGenerationJobs \
  --key '{"JobId": {"S": "job_TIMESTAMP"}}' \
  --output json
```

**Expected final status:** `"Status": "VideoGenerated"`

**Download final video:**
```bash
# Download for review
aws s3 cp s3://instagram-reel-pipeline-a60ad994/output_reels/reel_TIMESTAMP.mp4 ./test_output.mp4
```

---

## Troubleshooting

### Video Assembler Errors

**Check Lambda logs:**
```bash
aws logs filter-log-events \
  --log-group-name /aws/lambda/instagram-reel-video-assembler \
  --start-time $(($(date +%s) - 600))000 \
  --query 'events[*].message' \
  --output text
```

**Common issues:**
1. **FFmpeg errors:** Check Dockerfile has correct FFmpeg installation
2. **Memory errors:** Video assembler needs 2048MB+ (configured in deploy script)
3. **Timeout errors:** Video assembler timeout set to 900s (15 min) - should be sufficient
4. **Missing files:** Verify S3 keys are correct in DynamoDB

### Pipeline Not Triggering

**Verify Lambda invocations:**
```bash
# Check if audio generator invoked video assembler
aws logs filter-log-events \
  --log-group-name /aws/lambda/instagram-reel-audio-generator \
  --start-time $(($(date +%s) - 600))000 \
  --query 'events[*].message' \
  --output text | grep "Triggering video"
```

**Verify IAM permissions:**
```bash
aws iam get-role-policy \
  --role-name reel-pipeline-lambda-role \
  --policy-name reel-pipeline-lambda-policy \
  --output json | jq '.PolicyDocument.Statement[] | select(.Action[] | contains("lambda:InvokeFunction"))'
```

---

## Key Files Reference

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Script Generator | `infrastructure/lambda/script_generator/lambda_function.py` | OpenAI script generation |
| Audio Generator | `infrastructure/lambda/audio_generator/lambda_function.py` | ElevenLabs audio generation |
| Video Assembler | `infrastructure/lambda/video_assembler/lambda_function.py` | MoviePy video assembly |
| Deployment Script | `infrastructure/deploy_lambdas.sh` | Deploy all Lambdas |
| IAM Permissions | `infrastructure/update_lambda_permissions.sh` | Update Lambda invoke permissions |
| Test Scripts | `test_events/invoke_script_gen.sh` | Test script generation |
| | `test_events/invoke_audio_gen.sh` | Test audio generation |
| Video Assembler | `src/video_assembler.py` | Core video creation logic |
| Config | `src/config.py` | Path and parameter configuration |

---

## Success Criteria

### Pipeline is complete when:
- ✅ Single command (`./test_events/invoke_script_gen.sh`) triggers all three steps
- ✅ Script → Audio → Video all created automatically
- ✅ Final video appears in S3 `output_reels/`
- ✅ DynamoDB status updates through: `ScriptGenerated` → `AudioGenerated` → `VideoGenerated`
- ✅ Video matches quality of local examples in `output_reels/`
- ✅ Background music and minecraft.mp4 video properly integrated
- ✅ Dynamic text overlays work correctly
