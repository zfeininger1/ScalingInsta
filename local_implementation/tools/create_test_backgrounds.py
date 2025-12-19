"""
Create simple test videos using PIL and ffmpeg directly
Very lightweight approach
"""

import os
import subprocess
from PIL import Image, ImageDraw, ImageFont
from src.src import config


def create_simple_test_video(output_path: str, color: str, text: str, duration: int = 10):
    """
    Create a simple colored video with text using PIL + ffmpeg
    Much faster than MoviePy
    """
    # Create a temporary image
    temp_image = "temp_frame.png"
    
    # Create image with PIL
    img = Image.new('RGB', (config.VIDEO_WIDTH, config.VIDEO_HEIGHT), color)
    draw = ImageDraw.Draw(img)
    
    # Add text
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 100)
    except:
        font = ImageFont.load_default()
    
    # Calculate text position (centered)
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1] 
    position = ((config.VIDEO_WIDTH - text_width) // 2, (config.VIDEO_HEIGHT - text_height) // 2)
    
    # Draw text
    draw.text(position, text, fill='white', font=font)
    
    # Save image
    img.save(temp_image)
    
    # Convert to video using ffmpeg (loop the single image)
    cmd = [
        "ffmpeg",
        "-loop", "1",
        "-i", temp_image,
        "-t", str(duration),
        "-vf", f"fps={config.VIDEO_FPS}",
        "-y",
        output_path
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        os.remove(temp_image)
        
        if result.returncode == 0 and os.path.exists(output_path):
            size_mb = os.path.getsize(output_path) / (1024 * 1024)
            print(f"✅ Created {os.path.basename(output_path)} ({size_mb:.2f} MB)")
            return True
        else:
            print(f"❌ Failed to create {os.path.basename(output_path)}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        if os.path.exists(temp_image):
            os.remove(temp_image)
        return False


def create_all_backgrounds():
    """Create 10 simple test backgrounds"""
    print("\n" + "="*70)
    print("🎨 CREATING SIMPLE TEST BACKGROUNDS")
    print("="*70)
    print("Note: These are simple colored backgrounds for TESTING ONLY")
    print("Replace with real gameplay footage for production!")
    print("="*70 + "\n")
    
    backgrounds = [
        ("dodgerblue", "BG 1"),
        ("deeppink", "BG 2"),
        ("limegreen", "BG 3"),
        ("orange", "BG 4"),
        ("blueviolet", "BG 5"),
        ("crimson", "BG 6"),
        ("deepskyblue", "BG 7"),
        ("gold", "BG 8"),
        ("chartreuse", "BG 9"),
        ("hotpink", "BG 10"),
    ]
    
    success_count = 0
    for i, (color, text) in enumerate(backgrounds):
        output_path = os.path.join(config.BACKGROUNDS_DIR, f"bg_{i+1:02d}.mp4")
        
        if os.path.exists(output_path):
            print(f"⏭️  Skipping bg_{i+1:02d}.mp4 (exists)")
            success_count += 1
            continue
        
        print(f"Creating bg_{i+1:02d}.mp4 ({color})...")
        if create_simple_test_video(output_path, color, text, duration=10):
            success_count += 1
    
    print("\n" + "="*70)
    print(f"✅ COMPLETE: {success_count}/10 backgrounds created")
    print("="*70)
    
    # List backgrounds
    from background_manager import list_backgrounds
    list_backgrounds()


if __name__ == "__main__":
    create_all_backgrounds()
