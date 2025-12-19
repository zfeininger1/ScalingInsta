# Instagram Reel Generation Pipeline

## Visual Workflow

![Pipeline Diagram](pipeline_diagram.png)

## Pipeline Overview

### 1. Script Generation
**Tool**: `src/script_generator.py`
- Creates engaging animal fact stories
- Saves to `scripts/animal_X_<animal>.txt`
- Format: Short, engaging facts (20-30 seconds when spoken)

### 2. Audio Generation
**Tool**: `tools/generate_new_audio.py`
- Reads text files from `scripts/`
- Sends to ElevenLabs API for high-quality TTS
- Saves to `audio_files/animal_<animal>.mp3`
- **Cost**: ~$0.01-0.02 per audio file

### 3. Background Assets
**Videos**: `backgrounds/`
- Downloaded separately (minecraft.mp4, satisfying.mp4, etc.)
- Used as visual backdrop for reels

**Music**: `assets/music/background_music.mp3`
- Mixed at 15% volume with voice audio
- Creates professional soundscape

### 4. Video Assembly (CLI Tool)
**Tool**: `tools/create_video_cli.py`
```bash
python3 tools/create_video_cli.py \
  --background backgrounds/minecraft.mp4 \
  --audio audio_files/animal_platypuses.mp3 \
  --script scripts/animal_12_platypuses.txt \
  --output output_reels/platypuses_reel.mp4 \
  --dynamic
```

**Arguments**:
- `--background`: Path to background video
- `--audio`: Path to audio file
- `--script`: Path to script text file
- `--output`: Output video path
- `--dynamic`: Enable dynamic text overlays (recommended)
- `--position`: Text position (center/top/bottom)

**Processing** (`src/video_assembler.py`):
1. Load and resize background to Instagram format (1080x1920)
2. Create dynamic text overlays with emphasis
3. Mix voice audio with background music
4. Export as high-quality MP4

### 5. Output
**Location**: `output_reels/`
- Instagram-ready videos (1080x1920, 30fps)
- File size: 7-15 MB per video
- Duration: 20-60 seconds

## Automation Example

```bash
# Generate new script
python tools/generate_script.py animal_dolphins > scripts/animal_13_dolphins.txt

# Generate audio from ElevenLabs
python tools/generate_new_audio.py

# Create video
python3 tools/create_video_cli.py \
  --background backgrounds/minecraft.mp4 \
  --audio audio_files/animal_dolphins.mp3 \
  --script scripts/animal_13_dolphins.txt \
  --output output_reels/dolphins_reel.mp4 \
  --dynamic
```

## Storage Requirements
- **Scripts**: ~0.5 KB per file
- **Audio**: ~500 KB per file
- **Background Videos**: 2-5 MB per file
- **Output Reels**: 7-15 MB per file

**Total for 12 reels**: ~150-200 MB
