#!/usr/bin/env python3
"""
Batch generate 12 videos with specific backgrounds
"""

import os
import sys
from src.pathlib import Path

# Add local_implementation directory to path (parent of src)
BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR))

from src import config
from src.video_assembler import create_reel

def main():
    print("\n" + "="*70)
    print("🎬 BATCH GENERATING 12 VIDEOS")
    print("="*70)
    
    # Define groups
    groups = [
        {
            "background": "minecraft.mp4",
            "videos": [
                ("animal_1_penguins.txt", "animal_penguins.mp3", "penguins_reel.mp4"),
                ("animal_2_octopuses.txt", "animal_octopuses.mp3", "octopuses_reel.mp4"),
                ("animal_3_otters.txt", "animal_otters.mp3", "otters_reel.mp4"),
                ("animal_4_sloths.txt", "animal_sloths.mp3", "sloths_reel.mp4"),
            ]
        },
        {
            "background": "satisfying.mp4",
            "videos": [
                ("animal_5_dolphins.txt", "animal_dolphins.mp3", "dolphins_reel.mp4"),
                ("animal_6_elephants.txt", "animal_elephants.mp3", "elephants_reel.mp4"),
                ("animal_7_honey_badgers.txt", "animal_honey_badgers.mp3", "honey_badgers_reel.mp4"),
                ("animal_8_axolotls.txt", "animal_axolotls.mp3", "axolotls_reel.mp4"),
            ]
        },
        {
            "background": "subwaysurfers.mp4",
            "videos": [
                ("animal_9_chameleons.txt", "animal_chameleons.mp3", "chameleons_reel.mp4"),
                ("animal_10_kangaroos.txt", "animal_kangaroos.mp3", "kangaroos_reel.mp4"),
                ("animal_11_owls.txt", "animal_owls.mp3", "owls_reel.mp4"),
                ("animal_12_platypuses.txt", "animal_platypuses.mp3", "platypuses_reel.mp4"),
            ]
        }
    ]
    
    total_videos = sum(len(g["videos"]) for g in groups)
    current_video = 0
    
    for group in groups:
        bg_filename = group["background"]
        bg_path = os.path.join(config.BACKGROUNDS_DIR, bg_filename)
        
        if not os.path.exists(bg_path):
            print(f"\n❌ Background not found: {bg_filename} (Skipping group)")
            continue
            
        print(f"\n📺 Using Background: {bg_filename}")
        
        for script_file, audio_file, output_file in group["videos"]:
            current_video += 1
            print(f"\n[{current_video}/{total_videos}] Processing {output_file}...")
            
            script_path = os.path.join(config.SCRIPTS_DIR, script_file)
            audio_path = os.path.join(config.AUDIO_DIR, audio_file)
            output_path = os.path.join(config.OUTPUT_DIR, output_file)
            
            # Checks
            if not os.path.exists(script_path):
                print(f"   ❌ Script missing: {script_file}")
                continue
            if not os.path.exists(audio_path):
                print(f"   ❌ Audio missing: {audio_file}")
                continue
                
            # Read script
            with open(script_path, 'r') as f:
                script_text = f.read()
            
            try:
                create_reel(
                    script_text=script_text,
                    audio_path=audio_path,
                    output_path=output_path,
                    background_video=bg_path,
                    text_position='center',
                    use_dynamic_text=True
                )
                print(f"   ✅ Created: {output_file}")
            except Exception as e:
                print(f"   ❌ Failed: {e}")

    print("\n" + "="*70)
    print("✨ BATCH GENERATION COMPLETE")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
