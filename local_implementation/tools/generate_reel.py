"""
Main video generator
Orchestrates the complete reel generation pipeline
"""

import os
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Tuple

# Add local_implementation directory to path
BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR))

from src import config
import random
from src import config
from src.tts_engine import generate_tts
from src.video_assembler import create_reel
from src.storage_monitor import print_storage_report, cleanup_temp_audio
from src.background_manager import list_backgrounds


def generate_script(template_type: Optional[str] = None) -> Tuple[str, str]:
    """
    Generate a script from templates
    Restores functionality from missing script_generator module
    """
    if template_type is None:
        template_type = random.choice(list(config.TEMPLATES.keys()))
    
    if template_type not in config.TEMPLATES:
        # Fallback to random if invalid
        template_type = random.choice(list(config.TEMPLATES.keys()))
        
    templates = config.TEMPLATES[template_type]
    template = random.choice(templates)
    
    # Fill placeholders
    if template_type == "would_you_rather":
        opt1, opt2 = random.choice(config.WOULD_YOU_RATHER_OPTIONS)
        script = template.format(option1=opt1, option2=opt2)
    elif template_type == "facts":
        fact = random.choice(config.FACTS)
        script = template.format(fact=fact)
    elif template_type == "hot_takes":
        opinion = random.choice(config.HOT_TAKES)
        script = template.format(opinion=opinion)
    elif template_type == "worst_person":
        behavior = random.choice(config.BEHAVIORS)
        script = template.format(behavior=behavior)
    elif template_type == "reddit_stories":
        hook = random.choice(config.STORY_HOOKS)
        script = template.format(story_hook=hook)
    else:
        script = template
        
    return script, template_type



def generate_single_reel(
    template_type: Optional[str] = None,
    voice: Optional[str] = None,
    output_name: Optional[str] = None,
    use_dynamic_text: bool = False
) -> str:
    """
    Generate a single reel
    
    Args:
        template_type: Type of content (would_you_rather, facts, etc.)
        voice: TTS voice to use (not used in gTTS)
        output_name: Custom output filename
        use_dynamic_text: If True, use dynamic text sync; if False, use static text
    
    Returns:
        Path to generated reel
    
    Total file sizes:
        - Temp audio: ~0.5-2 MB (deleted after generation)
        - Output reel: ~5-15 MB (kept)
    """
    print("\n" + "="*70)
    print("🎬 GENERATING INSTAGRAM REEL")
    print("="*70)
    
    # 1. Generate script
    print("\n📝 Step 1: Generating script...")
    script, script_type = generate_script(template_type)
    print(f"   Type: {script_type}")
    print(f"   Script: {script[:80]}...")
    
    # 2. Generate audio
    print("\n🔊 Step 2: Generating text-to-speech (Google TTS)...")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Save to permanent audio directory
    audio_filename = f"audio_{script_type}_{timestamp}.mp3"
    audio_path = os.path.join(config.AUDIO_DIR, audio_filename)
    
    generate_tts(script, audio_path, voice)
    print(f"   ✅ Audio saved: audio_files/{audio_filename}")
    
    # 3. Create video
    print("\n🎥 Step 3: Assembling video...")
    if output_name is None:
        output_name = f"reel_{script_type}_{timestamp}.mp4"
    
    output_path = os.path.join(config.OUTPUT_DIR, output_name)
    
    create_reel(script, audio_path, output_path, use_dynamic_text=use_dynamic_text)
    
    # 4. Keep audio file (no longer deleting)
    print(f"   🎵 Audio preserved: audio_files/{audio_filename}")
    
    print("\n" + "="*70)
    print(f"✅ REEL COMPLETE: {output_name}")
    print("="*70 + "\n")
    
    return output_path


def generate_batch_reels(
    count: int,
    template_type: Optional[str] = None
) -> List[str]:
    """
    Generate multiple reels in batch
    
    Args:
        count: Number of reels to generate
        template_type: Template type (None for random variety)
    
    Returns:
        List of generated reel paths
    
    Storage impact:
        - count × 0.5-2 MB temp audio (deleted)
        - count × 5-15 MB output reels (kept)
        - Example: 10 reels = ~50-150 MB total
    """
    print("\n" + "="*70)
    print(f"🎬 BATCH GENERATING {count} REELS")
    print("="*70)
    
    output_paths = []
    
    for i in range(count):
        print(f"\n{'='*70}")
        print(f"Reel {i+1}/{count}")
        print(f"{'='*70}")
        
        output_path = generate_single_reel(template_type=template_type)
        output_paths.append(output_path)
    
    print("\n" + "="*70)
    print(f"✅ BATCH COMPLETE: {count} reels generated")
    print("="*70 + "\n")
    
    return output_paths


def main():
    """Main entry point with interactive menu"""
    print("\n" + "="*70)
    print("🎬 INSTAGRAM REEL GENERATOR")
    print("="*70)
    print("\nFREE Video Generation Pipeline")
    print("• Free script generation (templates)")
    print("• Free TTS (Edge-TTS)")
    print("• Free video assembly (FFmpeg)")
    print("• Cost: $0/month")
    print("="*70)
    
    # Check for backgrounds
    print("\n📁 Checking background videos...")
    backgrounds = list_backgrounds()
    
    if not backgrounds:
        print("\n❌ No background videos found!")
        print("Please add background videos before generating reels.")
        print("\nRun: python background_manager.py")
        print("For setup instructions.")
        return
    
    # Show menu
    print("\nWhat would you like to do?")
    print("1. Generate single reel")
    print("2. Generate batch reels")
    print("3. View storage report")
    print("4. Cleanup temp files")
    print("5. Exit")
    
    choice = input("\nEnter choice (1-5): ").strip()
    
    if choice == "1":
        print("\nTemplate types:")
        for i, template_type in enumerate(config.TEMPLATES.keys(), 1):
            print(f"  {i}. {template_type}")
        print(f"  {len(config.TEMPLATES) + 1}. Random")
        
        template_choice = input(f"\nSelect template (1-{len(config.TEMPLATES) + 1}): ").strip()
        
        if template_choice.isdigit():
            idx = int(template_choice) - 1
            if idx < len(config.TEMPLATES):
                template_type = list(config.TEMPLATES.keys())[idx]
            else:
                template_type = None
        else:
            template_type = None
        
        generate_single_reel(template_type=template_type)
        print_storage_report()
    
    elif choice == "2":
        count = input("\nHow many reels to generate? ").strip()
        if count.isdigit():
            generate_batch_reels(int(count))
            print_storage_report()
        else:
            print("Invalid number")
    
    elif choice == "3":
        print_storage_report()
    
    elif choice == "4":
        cleanup_temp_audio()
    
    elif choice == "5":
        print("\n👋 Goodbye!")
    
    else:
        print("\n❌ Invalid choice")


if __name__ == "__main__":
    main()
