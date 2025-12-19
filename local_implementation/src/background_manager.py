"""
Background video downloader
Downloads and manages background videos for reels
"""

import os
import requests
from pathlib import Path
import config
from storage_monitor import get_file_size_mb


def download_file(url: str, output_path: str) -> str:
    """
    Download file from URL
    
    Args:
        url: URL to download from
        output_path: Path to save file
    
    Returns:
        Path to downloaded file
    """
    print(f"📥 Downloading {os.path.basename(output_path)}...")
    
    response = requests.get(url, stream=True)
    response.raise_for_status()
    
    total_size = int(response.headers.get('content-length', 0))
    
    with open(output_path, 'wb') as f:
        downloaded = 0
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)
                if total_size > 0:
                    progress = (downloaded / total_size) * 100
                    print(f"   Progress: {progress:.1f}%", end='\r')
    
    print(f"\n   ✅ Downloaded: {get_file_size_mb(output_path):.2f} MB")
    
    return output_path


# Sample free background video sources (public domain/CC0)
# These are placeholders - users should download their own
SAMPLE_BACKGROUNDS = {
    "minecraft_parkour_1": {
        "url": "PLACEHOLDER - Add your video URL",
        "description": "Minecraft parkour gameplay",
        "estimated_size_mb": 50
    },
    "subway_surfers_1": {
        "url": "PLACEHOLDER - Add your video URL", 
        "description": "Subway Surfers gameplay",
        "estimated_size_mb": 40
    },
    "satisfying_1": {
        "url": "PLACEHOLDER - Add your video URL",
        "description": "Satisfying video compilation",
        "estimated_size_mb": 30
    }
}


def setup_backgrounds_manually():
    """
    Print instructions for manually setting up background videos
    """
    print("\n" + "="*70)
    print("📁 BACKGROUND VIDEO SETUP INSTRUCTIONS")
    print("="*70)
    print(f"\nBackground videos directory: {config.BACKGROUNDS_DIR}")
    print(f"\nTo add background videos:")
    print("\n1. Download background videos from these sources:")
    print("   • Pexels Videos (pexels.com/videos) - Free, no attribution")
    print("   • Pixabay (pixabay.com/videos) - Free, no attribution")
    print("   • YouTube Creative Commons videos")
    print("   • Record your own gameplay (Minecraft, Subway Surfers, etc.)")
    
    print("\n2. Recommended video types:")
    print("   • Minecraft parkour gameplay")
    print("   • Subway Surfers gameplay")
    print("   • GTA V gameplay")
    print("   • Satisfying/ASMR videos")
    print("   • Slime videos")
    print("   • Anything visually engaging!")
    
    print("\n3. Video requirements:")
    print("   • Duration: 60+ seconds (longer is better for variety)")
    print("   • Format: MP4, MOV, or AVI")
    print(f"   • Recommended size: Under {config.MAX_BACKGROUND_SIZE_MB}MB per file")
    print("   • Quality: 1080p or higher")
    
    print(f"\n4. Save videos to: {config.BACKGROUNDS_DIR}")
    
    print("\n5. Naming suggestions:")
    print("   • minecraft_parkour_1.mp4")
    print("   • subway_surfers_1.mp4")
    print("   • satisfying_slime_1.mp4")
    print("   • gta_gameplay_1.mp4")
    
    print("\n" + "="*70)
    print("💡 TIP: Download 10-20 different backgrounds for variety")
    print("💡 TIP: You can reuse backgrounds infinitely - they're randomly cropped")
    print(f"💡 TIP: Total backgrounds folder warning at {config.WARN_TOTAL_BACKGROUNDS_GB}GB")
    print("="*70 + "\n")


def list_backgrounds():
    """List all available background videos"""
    backgrounds = list(Path(config.BACKGROUNDS_DIR).glob("*.*"))
    
    if not backgrounds:
        print(f"\n❌ No background videos found in {config.BACKGROUNDS_DIR}")
        print("Run setup_backgrounds_manually() for instructions\n")
        return []
    
    print(f"\n📁 Available Background Videos ({len(backgrounds)}):")
    print("="*60)
    
    total_size = 0
    for bg in backgrounds:
        size_mb = get_file_size_mb(str(bg))
        total_size += size_mb
        print(f"   • {bg.name:<40} {size_mb:>8.2f} MB")
    
    print("="*60)
    print(f"Total size: {total_size:.2f} MB ({total_size/1024:.2f} GB)")
    print("="*60 + "\n")
    
    return backgrounds


if __name__ == "__main__":
    setup_backgrounds_manually()
    list_backgrounds()
