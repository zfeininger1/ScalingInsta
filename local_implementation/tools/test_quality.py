
import sys
from pathlib import Path

# Add src directory to path
BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR / "src"))

import config
from video_assembler import create_reel
import os

def test_quality():
    print("🧪 Testing Video Quality...")
    
    # Test script
    script = "This is a test video to verify the quality improvements. We increased the bitrate to 4000k and changed the preset to slow. Hopefully this fixes the foggy output issue."
    
    # Use existing audio or generate dummy one (for now assume we have one or just use one of the existing ones)
    # Let's use an existing audio file if available, otherwise we might fail.
    # We know 'animal_penguins.mp3' exists.
    audio_path = os.path.join(config.AUDIO_DIR, "animal_penguins.mp3")
    
    if not os.path.exists(audio_path):
        print("❌ No audio file found for testing.")
        return

    output_path = os.path.join(config.OUTPUT_DIR, "test_quality_subwaysurfers.mp4")
    bg_path = os.path.join(config.BACKGROUNDS_DIR, "subwaysurfers.mp4")
    
    if not os.path.exists(bg_path):
        print("❌ No background file found for testing.")
        return

    create_reel(
        script_text=script,
        audio_path=audio_path,
        output_path=output_path,
        background_video=bg_path,
        text_position='center',
        use_dynamic_text=True
    )
    
    print(f"✅ Test video created: {output_path}")

if __name__ == "__main__":
    test_quality()
