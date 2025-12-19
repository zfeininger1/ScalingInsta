"""
Download real gameplay videos for production use
Using yt-dlp to download from YouTube
"""

import subprocess
import os
from src.src import config
from src.storage_monitor import get_file_size_mb

# Free-to-use gameplay videos from YouTube
# These channels explicitly allow use of their footage
GAMEPLAY_VIDEOS = [
    {
        "name": "minecraft_parkour_1.mp4",
        "url": "https://www.youtube.com/watch?v=YOUR_VIDEO_ID",  # Placeholder
        "description": "Minecraft parkour - no copyright",
        "duration": 60
    },
]


def check_ytdlp():
    """Check if yt-dlp is installed"""
    try:
        result = subprocess.run(["yt-dlp", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ yt-dlp version: {result.stdout.strip()}")
            return True
    except FileNotFoundError:
        print("❌ yt-dlp not found")
        return False


def download_with_ytdlp(url: str, output_path: str, max_duration: int = 90):
    """
    Download video using yt-dlp with format optimizations
    
    Args:
        url: YouTube URL
        output_path: Output path
        max_duration: Max seconds to download
    """
    try:
        print(f"\n📥 Downloading: {os.path.basename(output_path)}")
        print(f"   URL: {url}")
        
        cmd = [
            "yt-dlp",
            "-f", "best[height<=1920][ext=mp4]",  # Best quality, max 1920p, mp4
            "--external-downloader", "ffmpeg",
            "--external-downloader-args", f"ffmpeg_i:-t {max_duration}",  # Limit duration
            "-o", output_path,
            url
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        
        if result.returncode == 0 and os.path.exists(output_path):
            size_mb = get_file_size_mb(output_path)
            print(f"   ✅ Downloaded: {size_mb:.2f} MB")
            return True
        else:
            print(f"   ❌ Failed: {result.stderr[:200]}")
            return False
    
    except subprocess.TimeoutExpired:
        print(f"   ❌ Timeout")
        return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def show_download_instructions():
    """
    Show instructions for manually downloading gameplay videos
    """
    print("\n" + "="*70)
    print("📥 PRODUCTION BACKGROUND VIDEO SETUP")
    print("="*70)
    print("\n🎮 RECOMMENDED APPROACH: Manual Download")
    print("="*70)
    
    print("\n**Step 1: Find Free-to-Use Gameplay Videos**")
    print("\nSearch YouTube for:")
    print("  • 'Minecraft parkour vertical no copyright'")
    print("  • 'Subway Surfers gameplay vertical free to use'")
    print("  • 'GTA 5 gameplay vertical no copyright'")
    print("  • 'Satisfying videos vertical free to use'")
    
    print("\n**Step 2: Download Videos**")
    print("\nOption A: Using yt-dlp (Recommended)")
    print("  1. Install: brew install yt-dlp")
    print("  2. Download: yt-dlp -f 'best[height<=1920]' <URL>")
    print("  3. Limit duration: add --external-downloader-args 'ffmpeg_i:-t 60'")
    
    print("\nOption B: Online Downloaders")
    print("  • https://ytdl-org.github.io/youtube-dl/")
    print("  • https://yt5s.com (web interface)")
    print("  • https://savefrom.net")
    
    print("\nOption C: Record Screen Capture")
    print("  • Use OBS Studio (free)")
    print("  • QuickTime Player (macOS)")
    print("  • Record 60-90 second clips")
    
    print("\n**Step 3: Optimize for Size (~10 MB target)**")
    print("\nUse FFmpeg to compress:")
    print("  ffmpeg -i input.mp4 -vf scale=1080:1920 \\")
    print("         -t 60 -crf 23 output.mp4")
    
    print("\n**Step 4: Save to backgrounds/ folder**")
    print(f"  Location: {config.BACKGROUNDS_DIR}")
    print("  Naming: minecraft_parkour_1.mp4, subway_surfers_1.mp4, etc.")
    
    print("\n**Example Video Sources:**")
    print("  • Minecraft: Search 'minecraft parkour no copyright'")
    print("  • Subway Surfers: Search 'subway surfers gameplay royalty free'")
    print("  • GTA V: Search 'gta 5 gameplay no copyright'")
    print("  • Satisfying: Search 'satisfying video no copyright'")
    
    print("\n" + "="*70)
    print("💡 TIPS:")
    print("="*70)
    print("  • Look for videos labeled 'No Copyright' or 'Free to Use'")
    print("  • Check video descriptions for usage rights")
    print("  • Download vertical (9:16) format when possible")
    print("  • Aim for 10-20 different backgrounds for variety")
    print("  • Target file size: 5-15 MB each")
    print("="*70 + "\n")
    
    print("🎬 AFTER DOWNLOADING:")
    print("  Run: python example_usage.py")
    print("  This will generate a test reel with your videos!")
    print("="*70 + "\n")


if __name__ == "__main__":
    if check_ytdlp():
        print("\n✅ yt-dlp is installed and ready")
        print("You can use it to download videos directly from YouTube")
    else:
        print("\n💡 Install yt-dlp for easy downloads:")
        print("   brew install yt-dlp")
    
    show_download_instructions()
