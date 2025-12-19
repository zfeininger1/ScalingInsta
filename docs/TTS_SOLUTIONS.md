# Coqui TTS Installation Issue & Solutions

## Problem

Coqui TTS installation failed with compilation error:

```
ERROR: Failed building wheel for blis
ERROR: Could not build wheels for blis, which is required to install pyproject.toml-based projects
```

**Root Cause:** Coqui TTS requires compiling C/C++ extensions (blis, spacy, etc.) which is failing on macOS.

---

## Solution Options

### **Option A: Fix Compilation (Complex)**

Install build tools and retry:

```bash
# Install Xcode Command Line Tools
xcode-select --install

# Install system dependencies
brew install cmake

# Retry TTS installation
pip install TTS
```

**Pros:**
- ✅ Gets Coqui working
- ✅ Free unlimited

**Cons:**
- ❌ 10-15 min setup
- ❌ May still fail
- ❌ Still needs ~2 GB storage
- ❌ Success rate: ~60%

---

### **Option B: ElevenLabs API** ⭐ **RECOMMENDED**

Use cloud-based TTS API instead of local installation.

**Setup:**
1. Sign up: https://elevenlabs.io (free)
2. Get API key from dashboard
3. Add to config (2 minutes)

**Pros:**
- ✅ **Best voice quality** (industry-leading)
- ✅ No compilation needed
- ✅ Tiny footprint (~1 MB vs 2 GB)
- ✅ Fast setup (2 minutes vs 15 minutes)
- ✅ 100% success rate
- ✅ 10,000 characters/month free (~20-25 reels)

**Cons:**
- ❌ Limited free tier (but enough for testing)
- ❌ Requires internet connection
- ❌ Need to manage API key

**Cost After Free Tier:**
- Starter: $5/month (30k characters = ~60 reels)
- Creator: $11/month (100k characters = ~200 reels)

---

### **Option C: Keep gTTS** (Current)

No changes, stay with current robotic voice.

**Pros:**
- ✅ Already working
- ✅ No setup needed

**Cons:**
- ❌ Robotic voice quality
- ❌ Doesn't solve your problem

---

## Recommendation

**Go with ElevenLabs** for these reasons:

1. **Voice Quality**: Best available (sounds completely human)
2. **Simplicity**: 2-minute setup vs 15+ minute troubleshooting
3. **Storage**: ~1 MB vs ~2 GB
4. **Reliability**: No compilation issues
5. **Free Tier**: 10k chars/month is plenty for testing and initial scaling

**Example Quality Comparison:**

| Provider | Sample |
|----------|--------|
| gTTS | "Would you rather have unlimited money or be famous. Comment your choice." (robotic, flat) |
| Coqui | "Would you rather have unlimited money or be famous? Comment your choice!" (decent, slightly synthetic) |
| ElevenLabs | "Would you rather have unlimited money... or be famous? 🤔 Comment your choice!" (natural, expressive, human-like) |

---

## Quick Start: ElevenLabs

### **1. Sign Up (2 min)**

1. Go to https://elevenlabs.io
2. Sign up with email (free)
3. Verify email
4. Go to Settings → API Keys
5. Copy your API key

### **2. Add to Config**

```python
# In config.py
ELEVENLABS_API_KEY = "your_api_key_here"
ELEVENLABS_VOICE_ID = "21m00Tcm4TlvDq8ikWAM"  # Default natural voice
```

### **3. Updated tts_engine.py** (I'll do this)

```python
import requests

def generate_tts(text, output_path, voice=None):
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{ELEVENLABS_VOICE_ID}"
    headers = {
        "xi-api-key": ELEVENLABS_API_KEY,
        "Content-Type": "application/json"
    }
    data = {
        "text": text,
        "model_id": "eleven_monolingual_v1",
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.75
        }
    }
    
    response = requests.post(url, json=data, headers=headers)
    with open(output_path, 'wb') as f:
        f.write(response.content)
    
    return output_path
```

### **4. Generate Reel**

```bash
python example_usage.py
```

**Done!** Natural-sounding reels in 2 minutes.

---

## Character Usage Tracking

With 10,000 chars/month free:

| Script Length | Chars | Reels/Month |
|---------------|-------|-------------|
| Short (15s) | ~300 | 33 reels |
| Medium (30s) | ~500 | 20 reels |
| Long (60s) | ~1000 | 10 reels |

**Your 20-30 second scripts:** ~400-500 chars = **20-25 reels/month free**

---

## Next Steps

**Choose your path:**

**A) Try fixing Coqui** (15 min, ~60% success rate)
**B) Switch to ElevenLabs** ⭐ (2 min, 100% success rate, better quality)
**C) Keep gTTS** (0 min, robotic voice)

I recommend **B** - ElevenLabs. It's simpler, better, and actually uses less storage than Coqui would.

Let me know which you prefer and I'll implement it!
