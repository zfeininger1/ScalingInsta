# AWS Instagram Reel Generation Pipeline

## Visual Architecture Diagram

![AWS Pipeline Architecture](aws_pipeline_diagram.png)

**Automated End-to-End Pipeline Flow**

```mermaid
flowchart TD
    Start([Manual Trigger]) --> ScriptGen[Script Generator Lambda<br/>OpenAI GPT-4o-mini]
    
    ScriptGen -->|1. Generate script| S3_Script[(S3: scripts/)]
    ScriptGen -->|2. Save metadata| DDB[(DynamoDB<br/>ReelGenerationJobs)]
    ScriptGen -->|3. Trigger async| AudioGen[Audio Generator Lambda<br/>ElevenLabs TTS]
    
    AudioGen -->|4. Read script| S3_Script
    AudioGen -->|5. Generate audio| S3_Audio[(S3: audio_files/)]
    AudioGen -->|6. Update status| DDB
    AudioGen -->|7. Trigger async| VideoGen[Video Assembler Lambda<br/>Docker + MoviePy]
    
    VideoGen -->|8. Read script & audio| S3_Script
    VideoGen -->|8. Read script & audio| S3_Audio
    VideoGen -->|9. Read background| S3_BG[(S3: backgrounds/<br/>minecraft.mp4)]
    VideoGen -->|10. Read music| S3_Music[(S3: assets/music/)]
    VideoGen -->|11. Generate video| S3_Video[(S3: output_reels/)]
    VideoGen -->|12. Update status| DDB
    
    Secrets[AWS Secrets Manager] -.->|OpenAI API Key| ScriptGen
    Secrets -.->|ElevenLabs API Key| AudioGen
    
    IAM[IAM Role<br/>reel-pipeline-lambda-role] -.->|Permissions| ScriptGen
    IAM -.->|Permissions| AudioGen
    IAM -.->|Permissions| VideoGen
    
    style Start fill:#e1f5ff
    style ScriptGen fill:#a8daff
    style AudioGen fill:#a8daff
    style VideoGen fill:#a8daff
    style S3_Script fill:#ffe6cc
    style S3_Audio fill:#ffe6cc
    style S3_Video fill:#ffe6cc
    style S3_BG fill:#ffe6cc
    style S3_Music fill:#ffe6cc
    style DDB fill:#d4edda
    style Secrets fill:#f8d7da
    style IAM fill:#d1ecf1
```

## Pipeline Flow

### 🎯 Trigger Point

**Automated Daily Execution**:
```bash
# EventBridge triggers automatically at 11:00 AM EST daily
# No manual intervention required
```

**Manual Trigger** (for testing):
```bash
./test_events/invoke_script_gen.sh
# OR
./infrastructure/test_automation.sh
```

### ⚡ Execution Flow (6-8 minutes total)

**0. EventBridge Trigger** (automated daily at 11:00 AM EST)
   - EventBridge rule `instagram-reel-daily-trigger` triggers
   - Invokes Script Generator Lambda with `{"template_type": "facts"}`
   - **No manual action required**

1. **Script Generation** (~30 seconds)
   - OpenAI generates factual, emoji-free 75-100 word script
   - Saves to S3 `scripts/script_TIMESTAMP_facts.txt`
   - Creates DynamoDB job record: `Status = "ScriptGenerated"`
   - Triggers audio generator (async)

2. **Audio Generation** (~10 seconds)
   - Downloads script from S3
   - ElevenLabs TTS generates natural speech
   - Saves to S3 `audio_files/audio_TIMESTAMP.mp3`
   - Updates DynamoDB: `Status = "AudioGenerated"`
   - Triggers video assembler (async)

3. **Video Assembly** (~3-5 minutes)
   - Downloads script, audio, minecraft.mp4 background, and music
   - MoviePy processes in Docker container:
     - Resizes background to 1080x1920 (9:16 Instagram format)
     - Creates dynamic text overlays (estimated timing)
     - Mixes audio with background music (15% volume)
     - Exports at 4000k bitrate for quality
   - Saves to S3 `output_reels/reel_TIMESTAMP.mp4`
   - Updates DynamoDB: `Status = "VideoGenerated"`

## AWS Resources

### EventBridge Rule
| Rule | Schedule | Target | Status |
|------|----------|--------|--------|
| `instagram-reel-daily-trigger` | Daily at 11:00 AM EST | Script Generator Lambda | ✅ Automated |

### Lambda Functions
| Function | Runtime | Memory | Timeout | Deployment |
|----------|---------|--------|---------|------------|
| `instagram-reel-script-generator` | Python 3.10 | 128 MB | 5 min | Zip |
| `instagram-reel-audio-generator` | Python 3.10 | 128 MB | 5 min | Zip |
| `instagram-reel-video-assembler` | Docker | 2048 MB | 15 min | Container |

### S3 Bucket Structure
```
s3://instagram-reel-pipeline-a60ad994/
├── scripts/              # Generated scripts (text)
├── audio_files/          # Generated audio (MP3)
├── output_reels/         # Final videos (MP4, 8-15 MB)
├── backgrounds/          # Background videos
│   └── minecraft.mp4    # Primary background
└── assets/
    └── music/           # Background music
        └── background_music.mp3
```

### DynamoDB Schema
```json
{
  "JobId": "job_TIMESTAMP",
  "CreatedAt": 1234567890,
  "ScriptKey": "scripts/script_TIMESTAMP_facts.txt",
  "AudioKey": "audio_files/audio_TIMESTAMP.mp3",
  "VideoKey": "output_reels/reel_TIMESTAMP.mp4",
  "Animal": "chimpanzee",
  "Status": "VideoGenerated",
  "UpdatedAt": 1234567890
}
```

### Secrets Manager
- `instagram-reel-elevenlabs-api-key` - ElevenLabs TTS API
- `instagram-reel-openai-api-key` - OpenAI GPT API

### IAM Permissions
```json
{
  "Effect": "Allow",
  "Action": [
    "s3:GetObject", "s3:PutObject",
    "dynamodb:PutItem", "dynamodb:UpdateItem",
    "secretsmanager:GetSecretValue",
    "lambda:InvokeFunction"
  ]
}
```

## Technical Details

### Script Generation
- **Model**: GPT-4o-mini (fast, cost-effective)
- **Prompt**: Factual, scientific tone, NO emojis
- **Length**: 75-100 words (15-30 seconds speaking time)
- **Format**: 3 paragraphs (Fact → Details → Call-to-action)

### Audio Generation
- **Service**: ElevenLabs API v0.2.27
- **Voice**: Adam (consistent, natural)
- **Model**: `eleven_turbo_v2_5`
- **Quality**: 44.1kHz, mono MP3

### Video Assembly
- **Container**: Docker (Amazon Linux 2 base)
- **Dependencies**: FFmpeg, MoviePy, PIL
- **Format**: 1080x1920 (9:16 vertical)
- **FPS**: 30
- **Bitrate**: 4000k (high quality)
- **Text**: Dynamic overlays with gold emphasis
- **Background**: Minecraft gameplay
- **Music**: Mixed at 15% volume

### Lambda Optimizations
- **Whisper disabled** in Lambda (uses estimated timing instead)
- **TMPDIR set to /tmp** for MoviePy temporary files
- **Working directory**: Changed to /tmp for write access
- **Async invocation**: Each Lambda triggers next stage without waiting

## Monitoring

### View Logs
```bash
# Script generator
aws logs tail /aws/lambda/instagram-reel-script-generator --follow

# Audio generator
aws logs tail /aws/lambda/instagram-reel-audio-generator --follow

# Video assembler (long-running)
aws logs tail /aws/lambda/instagram-reel-video-assembler --follow
```

### Check Status
```bash
# DynamoDB status
aws dynamodb get-item \
  --table-name ReelGenerationJobs \
  --key '{"JobId": {"S": "job_TIMESTAMP"}}'

# S3 files
aws s3 ls s3://instagram-reel-pipeline-a60ad994/output_reels/ --recursive | tail -5
```

### Download Video
```bash
aws s3 cp s3://instagram-reel-pipeline-a60ad994/output_reels/reel_TIMESTAMP.mp4 ./
```

## Cost Estimation (per video)

| Service | Usage | Cost |
|---------|-------|------|
| Lambda (Script) | ~30s, 128MB | $0.000001 |
| Lambda (Audio) | ~10s, 128MB | $0.000001 |
| Lambda (Video) | ~5min, 2048MB | $0.004 |
| OpenAI API | ~100 tokens | $0.00015 |
| ElevenLabs | ~100 chars | $0.003 |
| S3 Storage | ~13 MB | $0.0003/month |
| DynamoDB | 1 write | $0.000001 |
| **Total per video** | | **~$0.007** |

## Deployment

### Update Pipeline
```bash
cd infrastructure
./deploy_lambdas.sh
```

### Update IAM Permissions
```bash
./infrastructure/update_lambda_permissions.sh
```

## Testing

### Full Pipeline Test
```bash
./test_events/invoke_script_gen.sh
```

### Individual Lambda Test
```bash
# Script generator
./test_events/invoke_script_gen.sh

# Audio generator (requires existing script)
aws lambda invoke --function-name instagram-reel-audio-generator \
  --payload '{"job_id":"JOB_ID","script_key":"SCRIPT_KEY"}' response.json

# Video assembler (requires script + audio)
aws lambda invoke --function-name instagram-reel-video-assembler \
  --payload '{"job_id":"JOB_ID","script_key":"SCRIPT_KEY","audio_key":"AUDIO_KEY"}' response.json
```

---

**Status**: ✅ Fully Operational  
**Last Updated**: December 5, 2024  
**Total Pipeline Time**: 6-8 minutes per video
