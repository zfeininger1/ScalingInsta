#!/usr/bin/env python3
"""
Test script for generating octopuses video with dynamic text synchronization
Reuses the existing audio file and generates a new video with text that syncs with speech
"""

import os
import sys
from src.pathlib import Path

# Add parent directory to path
BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))

from src.src import config
from src.video_assembler import create_reel, split_into_segments, estimate_segment_timings
from moviepy.editor import AudioFileClip


def main():
    print("\n" + "="*70)
    print("🐙 OCTOPUSES DYNAMIC TEXT TEST")
    print("="*70)
    
    # 1. Load existing audio
    audio_path = os.path.join(config.AUDIO_DIR, "animal_octopuses.mp3")
    if not os.path.exists(audio_path):
        print(f"\n❌ Error: Audio file not found: {audio_path}")
        return
    
    print(f"\n🔊 Using existing audio: {audio_path}")
    
    # Get audio duration
    audio = AudioFileClip(audio_path)
    duration = audio.duration
    audio.close()
    print(f"   Duration: {duration:.2f} seconds")
    
    # 2. Load script text
    script_path = os.path.join(config.SCRIPTS_DIR, "animal_2_octopuses.txt")
    if not os.path.exists(script_path):
        print(f"\n❌ Error: Script file not found: {script_path}")
        return
    
    with open(script_path, 'r') as f:
        script_text = f.read()
    
    print(f"\n📝 Script loaded:")
    print(f"   {script_text[:100]}...")
    
    # 3. Show text segmentation preview
    print(f"\n✂️  Text Segmentation Preview:")
    segments = split_into_segments(script_text)
    timings = estimate_segment_timings(segments, duration)
    
    print(f"   Total segments: {len(segments)}")
    print(f"\n   Timing breakdown:")
    for i, (segment, start, end) in enumerate(timings, 1):
        print(f"   [{start:.1f}s - {end:.1f}s] {segment[:60]}{'...' if len(segment) > 60 else ''}")
    
    # 4. Generate video with dynamic text
    print(f"\n🎥 Generating video with dynamic text sync...")
    output_path = os.path.join(config.OUTPUT_DIR, "octopuses_dynamic_text.mp4")
    
    create_reel(
        script_text=script_text,
        audio_path=audio_path,
        output_path=output_path,
        use_dynamic_text=True,
        text_position='center'
    )
    
    print("\n" + "="*70)
    print(f"✅ DYNAMIC TEXT VIDEO COMPLETE")
    print(f"   Output: {output_path}")
    print("="*70 + "\n")
    
    print("🎬 Next steps:")
    print("   1. Play the video to review the dynamic text synchronization")
    print("   2. Check if timing matches the speech flow")
    print("   3. Adjust timing parameters if needed")


if __name__ == "__main__":
    main()
