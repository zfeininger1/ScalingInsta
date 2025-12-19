# Known Issues & Troubleshooting

## Current Status

✅ **Working Components:**
- Script generator (5 template types)
- Background video management (10 test videos created, 14 MB total)
- Video assembly pipeline (tested individually)
- Storage monitoring  
- File size tracking

❌ **Issues Encountered:**

### Edge-TTS 403 Error

**Problem:** Microsoft Edge TTS API returning 403 errors

```
403, message='Invalid response status', url='wss://speech.platform.bing.com/consumer/speech/synthesize/readaloud/edge/v1'
```

**Cause:** The free Edge-TTS service is experiencing connection issues, likely due to:
- Rate limiting
- Authentication token issues
- Temporary service outage
- Network restrictions

**Solutions:**

1. **Wait and Retry** (Temporary issue)
   - Edge-TTS service may be temporarily unavailable
   - Try again in a few hours/days

2. **Alternative TTS Options:**
   
   **Option A: gTTS (Google TTS)** - FREE
   ```bash
   pip install gtts
   ```
   ```python
   from gtts import gTTS
   tts = gTTS("Your text here", lang='en')
   tts.save("output.mp3")
   ```
   - ✅ Free, unlimited
   - ✅ Simple to use
   - ❌ Less natural sounding than Edge-TTS
   - ❌ Requires internet connection

   **Option B: pyttsx3 (Offline TTS)** - FREE
   ```bash
   pip install pyttsx3
   ```
   ```python
   import pyttsx3
   engine = pyttsx3.init()
   engine.save_to_file("Your text", "output.mp3")
   engine.runAndWait()
   ```
   - ✅ Completely offline
   - ✅ Free, unlimited
   - ❌ Very robotic voice
   - ❌ Lower quality

   **Option C: Coqui TTS (Local AI)** - FREE
   ```bash
   pip install TTS
   ```
   - ✅ High quality, natural voices
   - ✅ Runs locally
   - ❌ Requires more setup
   - ❌ Larger file size

   **Option D: Paid Services** (If budget allows)
   - ElevenLabs ($5-$330/month) - Best quality
   - Google Cloud TTS ($4/million chars)
   - Azure TTS ($4/million chars)

3. **Recommended Next Step:**
   
   Use **gTTS** as a fallback:
   ```python
   # Add to tts_engine.py
   def generate_tts_gtts(text: str, output_path: str):
       from gtts import gTTS
       tts = gTTS(text, lang='en')
       tts.save(output_path)
       return output_path
   ```

## Workaround for Testing

Since Edge-TTS is currently not working, here's how to test the complete pipeline:

### Manual TTS Testing

1. **Create a test audio file manually:**
   ```bash
   # Use macOS say command
   say "Would you rather have unlimited money or be famous?" -o temp_audio/test.aiff
   ffmpeg -i temp_audio/test.aiff temp_audio/test.mp3
   ```

2. **Test video assembly directly:**
   ```python
   from video_assembler import create_reel
   
   create_reel(
       script_text="Would you rather have unlimited money or be famous?",
       audio_path="temp_audio/test.mp3",
       output_path="output_reels/manual_test.mp4"
   )
   ```

## Background Videos

✅ Successfully created 10 test background videos:
- Total size: 14.05 MB
- Format: MP4 (colored backgrounds for testing)
- Duration: 10 seconds each
- Ready to use

**Note:** For production, replace these with:
- Minecraft parkour gameplay
- Subway Surfers gameplay  
- GTA V gameplay
- Satisfying/ASMR videos

## Next Steps

1. **Fix TTS Issue:**
   - Wait for Edge-TTS to recover, OR
   - Implement gTTS as fallback, OR
   - Use paid TTS service

2. **Test Complete Pipeline:**
   - Generate full reel with working TTS
   - Verify output quality
   - Test batch generation

3. **Production Ready:**
   - Replace test backgrounds with real footage
   - Scale to 20+ reels/day
   - Implement Instagram posting automation

## File Sizes Summary

| Component | Size | Status |
|-----------|------|--------|
| **10 Background Videos** | 14 MB | ✅ Created |
| **Generated Reels** | 0 MB | ⏸️ Pending TTS fix |
| **Temp Audio** | 0 MB | ⏸️ Pending TTS fix |

**Expected after TTS fix:**
- Per reel: 5-15 MB
- 10 reels: ~50-150 MB
- 100 reels: ~500 MB - 1.5 GB
