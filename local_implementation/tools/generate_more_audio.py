#!/usr/bin/env python3
"""
Generate audio for 4 MORE animal scripts using ElevenLabs
"""

import os
import sys
from src.pathlib import Path

# Add parent directory to path
BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))

from src.src import config
from src.tts_engine import generate_tts

def main():
    print("\n" + "="*70)
    print("🎙️  GENERATING AUDIO FOR 4 MORE SCRIPTS")
    print("="*70)
    
    scripts_to_process = [
        ("animal_9_chameleons.txt", "animal_chameleons.mp3"),
        ("animal_10_kangaroos.txt", "animal_kangaroos.mp3"),
        ("animal_11_owls.txt", "animal_owls.mp3"),
        ("animal_12_platypuses.txt", "animal_platypuses.mp3"),
    ]
    
    for script_filename, audio_filename in scripts_to_process:
        script_path = os.path.join(config.SCRIPTS_DIR, script_filename)
        audio_path = os.path.join(config.AUDIO_DIR, audio_filename)
        
        if not os.path.exists(script_path):
            print(f"\n❌ Script not found: {script_filename}")
            continue
            
        if os.path.exists(audio_path):
            print(f"\n⚠️  Audio already exists: {audio_filename} (Skipping)")
            continue
            
        print(f"\n📄 Processing: {script_filename}")
        
        # Read script
        with open(script_path, 'r') as f:
            text = f.read().strip()
            
        print(f"   Text length: {len(text)} chars")
        
        # Generate audio
        try:
            generate_tts(text, audio_path)
            print(f"   ✅ Saved to: {audio_filename}")
        except Exception as e:
            print(f"   ❌ Failed to generate audio: {e}")

    print("\n" + "="*70)
    print("✨ AUDIO GENERATION COMPLETE")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
