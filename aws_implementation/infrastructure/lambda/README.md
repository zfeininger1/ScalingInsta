# Phase 2: Lambda Functions - Implementation Notes

## Overview
Created three Lambda functions for the Instagram Reel pipeline. All functions are ready for deployment, with one important note about the Video Assembler.

## Lambda Functions Created

### 1. Script Generator (`infrastructure/lambda/script_generator/`)
✅ **Status**: Complete and ready for deployment

**Functionality**:
- Generates NEW scripts using template-based logic
- 5 template types: would_you_rather, facts, hot_takes, worst_person, reddit_stories
- Randomly fills templates with variables from embedded config
- Uploads generated script to S3 `scripts/` folder
- Creates DynamoDB job record with JobId, ScriptKey, TemplateType, Status

**Dependencies**: `boto3` (included in Lambda runtime)

**Environment Variables Needed**:
- `S3_BUCKET_NAME`
- `DYNAMODB_TABLE_NAME`

---

### 2. Audio Generator (`infrastructure/lambda/audio_generator/`)
✅ **Status**: Complete and ready for deployment

**Functionality**:
- Reads NEW script from S3 using script_key from previous step
- Retrieves ElevenLabs API key from Secrets Manager
- Generates audio using ElevenLabs API (voice: Adam, model: eleven_turbo_v2_5)
- Uploads MP3 to S3 `audio_files/` folder
- Updates DynamoDB job with AudioKey

**Dependencies**: `elevenlabs==0.2.27`, `boto3`

**Environment Variables Needed**:
- `S3_BUCKET_NAME`
- `DYNAMODB_TABLE_NAME`
- `SECRET_NAME`

---

### 3. Video Assembler (`infrastructure/lambda/video_assembler/`)
⚠️ **Status**: Placeholder implementation - requires completion

**Current Implementation**:
- Downloads script, audio, and background from S3
- Selects random background video
- Downloads background music
- **Placeholder for MoviePy+Whisper video assembly**
- Updates DynamoDB with status

**Dependencies**: `boto3` (MoviePy/Whisper commented out)

**Environment Variables Needed**:
- `S3_BUCKET_NAME`
- `DYNAMODB_TABLE_NAME`

**Important Notes**:
> [!WARNING]
> The Video Assembler currently has a **placeholder implementation**. Full MoviePy + Whisper integration requires:
> - Large dependencies (moviepy, Pillow, whisper-timestamped, openai-whisper)
> - FFmpeg Lambda Layer
> - Increased Lambda ephemeral storage (10 GB)
> - Potentially longer execution time
>
> **Options**:
> 1. Complete Lambda implementation with layers + large storage
> 2. Use ECS Fargate for video processing (recommended if timeouts occur)
> 3. Keep video processing on EC2 and only migrate script/audio to Lambda

---

## Next Steps

### Immediate Actions
1. **Package Lambda functions** - Create deployment packages with dependencies
2. **Deploy to AWS Lambda** - Create functions with proper IAM role and environment variables
3. **Test individually** - Verify each Lambda works independently

### Video Assembler Decision
Before full pipeline testing, we need to decide:
- **Option A**: Complete MoviePy implementation in Lambda (may hit resource limits)
- **Option B**: Use ECS Fargate task for video processing
- **Option C**: Hybrid approach (Lambda for script/audio, EC2/local for video)

What's your preference for handling video assembly?
