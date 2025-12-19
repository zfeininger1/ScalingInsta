"""
Quick start example - Generate your first reel
"""

import os
import asyncio
import sys
from pathlib import Path

# Add local_implementation directory to path
BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.generate_reel import generate_single_reel
from src.storage_monitor import print_storage_report
from src.background_manager import list_backgrounds, setup_backgrounds_manually


def quick_start():
    """Quick start guide for first-time users"""
    
    print("\n" + "="*70)
    print("🚀 QUICK START - Instagram Reel Generator")
    print("="*70)
    
    # Step 1: Check backgrounds
    print("\n📋 Step 1: Checking for background videos...")
    backgrounds = list_backgrounds()
    
    if not backgrounds:
        print("\n❌ No background videos found!")
        print("\nYou need to add background videos first.")
        setup_backgrounds_manually()
        print("\n💡 After adding backgrounds, run this script again.")
        return
    
    print(f"✅ Found {len(backgrounds)} background video(s)")
    
    # Step 2: Generate example reel
    print("\n📋 Step 2: Generating your first reel...")
    print("(This will take 30-60 seconds)")
    
    try:
        output_path = generate_single_reel(
            template_type="would_you_rather",  # Start with a simple template
            output_name="example_reel.mp4"
        )
        
        print(f"\n🎉 SUCCESS! Your first reel is ready!")
        print(f"📁 Location: {output_path}")
        print(f"\n💡 Open the file to view your generated reel!")
        
        # Step 3: Show storage report
        print("\n📋 Step 3: Storage report...")
        print_storage_report()
        
        print("\n" + "="*70)
        print("✅ QUICK START COMPLETE!")
        print("="*70)
        print("\nNext steps:")
        print("• View your generated reel")
        print("• Run 'python generate_reel.py' for interactive menu")
        print("• Generate batch reels for scaling")
        print("• Upload to Instagram accounts")
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error generating reel: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure FFmpeg is installed (brew install ffmpeg)")
        print("2. Install requirements: pip install -r requirements.txt")
        print("3. Check that background videos are valid MP4 files")


if __name__ == "__main__":
    quick_start()
