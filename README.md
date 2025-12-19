# Instagram Reel Generator 🎬

**Automated animal fact videos with ElevenLabs TTS and dynamic text overlays**

Generate Instagram-ready reels at scale with professional quality text-to-speech and synchronized text animations. This project works as both a local generation tool and a fully automated AWS pipeline.

## 📁 Project Structure

The project is organized into two main sections: local development/generation and AWS cloud deployment.

```
ScalingInsta/
├── local_implementation/       # Local development & generation
│   ├── src/                    # Core python modules
│   ├── tools/                  # Utility scripts for local generation
│   ├── assets/                 # Media assets (music, etc.)
│   ├── backgrounds/            # Background videos
│   ├── scripts/                # Input text files (animal facts)
│   ├── audio_files/            # Generated TTS audio
│   └── output_reels/           # Final video outputs
│
├── aws_implementation/         # AWS Deployment & Testing
│   ├── infrastructure/         # Terraform config & deployment scripts
│   └── test_events/            # Lambda payloads & invocation scripts
│
└── docs/                       # Documentation
    ├── README.md               # This file
    ├── FULL_PIPELINE_PROCESS.md # Detailed pipeline docs
    └── aws_pipeline_architecture_v3.md # Architecture diagrams
```

## 🚀 Quick Start (Local Generation)

### Generate All 12 Animal Videos

```bash
python3 local_implementation/tools/generate_all_videos.py
```

This will create 12 videos across 3 background types:
- **Minecraft background**: Penguins, Octopuses, Otters, Sloths
- **Satisfying background**: Dolphins, Elephants, Honey Badgers, Axolotls
- **Subway Surfers background**: Chameleons, Kangaroos, Owls, Platypuses

### Generate Single Video

```bash
python3 local_implementation/tools/example_usage.py
```

## ☁️ AWS Deployment

The project serves as a fully automated serverless pipeline on AWS.

### Deploy Pipeline
1. Navigate to the infrastructure directory:
   ```bash
   cd aws_implementation/infrastructure
   ```
2. Run the deployment script:
   ```bash
   ./deploy_lambdas.sh
   ```

### Trigger AWS Pipeline
You can manually invoke the pipeline from the project root:
```bash
./aws_implementation/test_events/invoke_script_gen.sh
```

## ✨ Features

- **ElevenLabs TTS**: Professional voice narration
- **Whisper Sync**: Word-level timestamp alignment for dynamic text
- **Dynamic Text Overlays**: Text appears in sync with audio
- **AWS Serverless**: Lambda, EventBridge, S3, and DynamoDB architecture
- **Automated Scheduling**: Runs automatically creates new reels
- **Optimized Output**: 7-10MB videos, 30-40 seconds each

## 📊 Output Specifications

- **Resolution**: 1080x1920 (9:16, Instagram Reels format)
- **Duration**: 30-40 seconds
- **File Size**: 7-10 MB
- **Format**: MP4 (H.264 + AAC)

## 🔧 Configuration

Edit `local_implementation/src/config.py` to customize:
- Video dimensions and FPS
- Text styling (font, color, size)
- ElevenLabs API settings
- File size limits

## 📦 Dependencies

```bash
pip install -r requirements.txt
```

Key dependencies:
- `moviepy` - Video editing
- `elevenlabs` - Text-to-speech
- `whisper` - Audio transcription
- `PIL` - Text rendering

## 📝 Adding New Content

1. Create script file in `local_implementation/scripts/animal_XX_name.txt`
2. Run audio generation tool: `python3 local_implementation/tools/generate_new_audio.py`
3. Add entry to `local_implementation/tools/generate_all_videos.py`
4. Run batch generation

## 📚 Documentation

See `docs/` folder for:
- Full Pipeline documentation
- Architecture diagrams
- Deployment notes

## ✅ Status

- [x] Project structure reorganized (Local vs AWS)
- [x] AWS Pipeline Deployed & Verified
- [x] Local generation tools functional
- [x] Documentation updated

## 🚀 Ready for Production!
