# Instagram Reel Generator 🎬

Generate Instagram "brainrot" reels at scale - **completely free**!

## 💰 Cost: $0/month

This system uses 100% free tools:
- ✅ Free script generation (template-based)
- ✅ Free TTS (Microsoft Edge-TTS)
- ✅ Free video processing (FFmpeg + MoviePy)
- ✅ No API costs, no subscriptions

---

## 📊 File Size Reference

### **Storage Requirements**

| Component | Size per File | Notes |
|-----------|--------------|-------|
| **Background Videos** | 30-100 MB each | Download once, reuse infinitely |
| **Temp Audio (TTS)** | 0.5-2 MB each | Auto-deleted after generation |
| **Generated Reels** | 5-15 MB each | Final output, kept permanently |

### **Storage Limits (Configurable in config.py)**

- ⚠️ Max background video: **100 MB**
- ⚠️ Max generated reel: **20 MB**
- ⚠️ Total backgrounds warning: **5 GB**
- ⚠️ Total output reels warning: **10 GB**

### **Example Storage Usage**

```
10 background videos × 50 MB = 500 MB (one-time)
100 generated reels × 10 MB = 1 GB
Total: ~1.5 GB
```

**💡 Tip**: Background videos are reused infinitely, so storage scales mainly with output reels.

---

## 🚀 Quick Start

### **1. Install Dependencies**

```bash
# Install Python packages
pip install -r requirements.txt

# Install FFmpeg (if not already installed)
brew install ffmpeg  # macOS
```

### **2. Add Background Videos**

```bash
# View setup instructions
python background_manager.py
```

**Where to get free background videos:**
- [Pexels Videos](https://pexels.com/videos) - Free, no attribution
- [Pixabay Videos](https://pixabay.com/videos) - Free, no attribution
- YouTube (Creative Commons)
- Record your own gameplay

**Recommended backgrounds:**
- Minecraft parkour gameplay
- Subway Surfers gameplay
- GTA V gameplay
- Satisfying/ASMR videos
- Slime videos

**Save to:** `backgrounds/` folder

### **3. Generate Your First Reel**

```bash
python example_usage.py
```

This will:
1. Check for background videos
2. Generate an example reel
3. Show storage report

**Output:** `output_reels/example_reel.mp4` (~5-15 MB)

---

## 📖 Usage

### **Interactive Menu**

```bash
python generate_reel.py
```

Options:
1. Generate single reel
2. Generate batch reels
3. View storage report
4. Cleanup temp files

### **Programmatic Usage**

```python
from generate_reel import generate_single_reel, generate_batch_reels

# Generate single reel
reel_path = generate_single_reel(
    template_type="would_you_rather",  # or "facts", "hot_takes", etc.
    output_name="my_reel.mp4"
)

# Generate 10 reels at once
reel_paths = generate_batch_reels(
    count=10,
    template_type=None  # Random variety
)
```

### **Content Types Available**

1. **would_you_rather** - "Would you rather X or Y?"
2. **facts** - "Did you know that...?"
3. **hot_takes** - "Hot take: ..."
4. **worst_person** - "The worst type of person..."
5. **reddit_stories** - "Reddit story time!"

---

## 📁 Project Structure

```
ScalingInsta/
├── backgrounds/           # Background videos (30-100 MB each)
├── temp_audio/           # Temporary TTS audio (auto-deleted)
├── output_reels/         # Generated reels (5-15 MB each)
├── config.py             # Configuration & templates
├── script_generator.py   # Script generation
├── tts_engine.py         # Text-to-speech (Edge-TTS)
├── video_assembler.py    # Video assembly pipeline
├── background_manager.py # Background video management
├── storage_monitor.py    # File size monitoring
├── generate_reel.py      # Main generator
├── example_usage.py      # Quick start example
└── requirements.txt      # Dependencies
```

---

## 🎯 Features

### **Script Generation**
- Template-based content creation
- Multiple content types
- Unlimited free generation
- Easy to add custom templates

### **Text-to-Speech**
- Free Microsoft Edge-TTS
- Multiple voice options
- Natural-sounding speech
- No API limits

### **Video Assembly**
- Instagram-optimized format (9:16, 1080x1920)
- Automatic background selection
- Text overlay with styling
- Random video cropping for variety
- Bitrate optimization for file size

### **Storage Management**
- File size monitoring
- Automatic warnings
- Temp file cleanup
- Storage reports

---

## ⚙️ Configuration

Edit `config.py` to customize:

```python
# Video settings
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
VIDEO_FPS = 30

# Text overlay
TEXT_FONT_SIZE = 70
TEXT_COLOR = 'white'
TEXT_STROKE_COLOR = 'black'

# TTS voices
TTS_VOICES = [
    "en-US-GuyNeural",
    "en-US-JennyNeural",
    # Add more voices...
]

# File size limits
MAX_BACKGROUND_SIZE_MB = 100
MAX_REEL_SIZE_MB = 20
```

---

## 📊 Storage Monitoring

### **View Storage Report**

```bash
python storage_monitor.py
```

**Sample output:**
```
📊 STORAGE REPORT
================================================================
📁 Background Videos:
   Total Size: 0.5 GB
   File Count: 10

🎬 Generated Reels:
   Total Size: 1.2 GB
   File Count: 120

🔊 Temp Audio Files:
   Total Size: 0.0 MB
   File Count: 0
================================================================
```

### **Cleanup Temp Files**

```python
from storage_monitor import cleanup_temp_audio
cleanup_temp_audio()
```

---

## 🎬 Output Specifications

**Generated reels are Instagram-ready:**
- ✅ Aspect ratio: 9:16 (1080x1920)
- ✅ Format: MP4 (H.264 + AAC)
- ✅ FPS: 30
- ✅ Duration: 15-90 seconds
- ✅ File size: 5-15 MB (optimized)
- ✅ Bitrate: 3000k (good quality, manageable size)

---

## 🔧 Troubleshooting

### **"No background videos found"**
- Add videos to `backgrounds/` folder
- Run `python background_manager.py` for instructions

### **"FFmpeg not found"**
```bash
brew install ffmpeg  # macOS
```

### **"ModuleNotFoundError"**
```bash
pip install -r requirements.txt
```

### **Generated reel too large**
- Edit `config.py`: Lower `VIDEO_FPS` or video bitrate
- Use shorter scripts
- Compress background videos

### **Text not displaying properly**
- Check font availability: 'Arial-Bold'
- Adjust `TEXT_FONT_SIZE` in config.py

---

## 📈 Scaling Up

### **Daily Generation Example**

```python
# Generate 20 reels per day
from generate_reel import generate_batch_reels

daily_reels = generate_batch_reels(count=20)

# Storage: 20 reels × 10 MB = 200 MB/day
# After 30 days: ~6 GB total
```

### **Storage Management Tips**
1. Delete old reels after posting
2. Compress background videos if needed
3. Monitor storage with `storage_monitor.py`
4. Use external drive for large batches

---

## 🚀 Next Steps

After video generation is working:

1. **Instagram Automation** - Build posting system
2. **Multi-Account Management** - Handle multiple accounts
3. **Scheduling** - Auto-post on schedule
4. **Analytics** - Track performance
5. **Content Variations** - Add more templates

---

## 📝 Adding Custom Templates

Edit `config.py`:

```python
TEMPLATES = {
    "your_custom_type": [
        "Template text with {variable}",
        "Another template with {variable}",
    ]
}

# Add variables
YOUR_VARIABLES = [
    "option 1",
    "option 2",
]
```

Then update `script_generator.py` to handle your custom type.

---

## 💡 Tips for Best Results

1. **Backgrounds**: Use 10-20 different videos for variety
2. **Duration**: Keep scripts 15-60 seconds for best engagement
3. **Templates**: Mix different content types to avoid repetition
4. **Voices**: Rotate between different TTS voices
5. **Testing**: Generate a few reels first, review quality
6. **Storage**: Monitor with `storage_monitor.py` regularly

---

## ⚠️ Important Notes

- **Instagram TOS**: Automation may violate Instagram's terms
- **Copyright**: Use royalty-free background videos only
- **Quality**: Review generated reels before posting
- **Rate Limits**: Don't post too frequently from one account

---

## 📞 Support

For issues:
1. Check troubleshooting section
2. Verify FFmpeg installation
3. Check background video formats
4. Review storage limits

---

## 🎉 You're Ready!

Start generating reels:
```bash
python example_usage.py
```

Happy scaling! 🚀
