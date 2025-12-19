#!/usr/bin/env python3
"""
CLI tool to create Instagram reels from existing background video and audio files.
Usage:
    python tools/create_video_cli.py --background path/to/bg.mp4 --audio path/to/audio.mp3 --script path/to/script.txt [options]
"""

import argparse
import os
import sys
from pathlib import Path
from datetime import datetime

# Add project root to python path
project_root = str(Path(__file__).parent.parent)
if project_root not in sys.path:
    sys.path.append(project_root)
    
# Add src directory to python path so internal imports work
src_dir = os.path.join(project_root, "src")
if src_dir not in sys.path:
    sys.path.append(src_dir)

from src import config
from src.video_assembler import create_reel

def main():
    parser = argparse.ArgumentParser(description="Create Instagram reel from background video and audio")
    
    # Required arguments
    parser.add_argument("--background", "-b", required=True, help="Path to background video file")
    parser.add_argument("--audio", "-a", required=True, help="Path to audio file")
    parser.add_argument("--script", "-s", required=True, help="Path to text file containing the script")
    
    # Optional arguments
    parser.add_argument("--output", "-o", help="Path for output video file")
    parser.add_argument("--dynamic", "-d", action="store_true", help="Enable dynamic text overlay")
    parser.add_argument("--position", "-p", choices=['center', 'top', 'bottom'], default='center', help="Text position")
    
    args = parser.parse_args()
    
    # Validate inputs
    if not os.path.exists(args.background):
        print(f"Error: Background file not found: {args.background}")
        sys.exit(1)
        
    if not os.path.exists(args.audio):
        print(f"Error: Audio file not found: {args.audio}")
        sys.exit(1)
        
    if not os.path.exists(args.script):
        print(f"Error: Script file not found: {args.script}")
        sys.exit(1)
        
    # Read script text
    with open(args.script, 'r') as f:
        script_text = f.read().strip()
        
    if not script_text:
        print("Error: Script file is empty.")
        sys.exit(1)
        
    # Determine output path
    output_path = args.output
    if not output_path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"output_{timestamp}.mp4"
        output_path = os.path.join(config.OUTPUT_DIR, filename)
        
    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Create reel
    try:
        create_reel(
            script_text=script_text,
            audio_path=args.audio,
            output_path=output_path,
            background_video=args.background,
            text_position=args.position,
            use_dynamic_text=args.dynamic
        )
        print(f"\nSuccess! Video saved to: {output_path}")
    except Exception as e:
        print(f"\nError creating reel: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
