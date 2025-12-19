"""
Storage monitoring utilities
Tracks file sizes and provides warnings when limits are approached
"""

import os
from pathlib import Path
from typing import Dict, List, Tuple
import config


def get_file_size_mb(filepath: str) -> float:
    """Get file size in megabytes"""
    try:
        size_bytes = os.path.getsize(filepath)
        return size_bytes / (1024 * 1024)
    except FileNotFoundError:
        return 0.0


def get_directory_size_gb(directory: str) -> float:
    """Get total directory size in gigabytes"""
    total_size = 0
    try:
        for dirpath, dirnames, filenames in os.walk(directory):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                try:
                    total_size += os.path.getsize(filepath)
                except (OSError, FileNotFoundError):
                    continue
        return total_size / (1024 * 1024 * 1024)
    except FileNotFoundError:
        return 0.0


def get_storage_report() -> Dict:
    """
    Generate comprehensive storage report
    
    Returns:
        Dictionary with storage statistics and warnings
    """
    report = {
        "backgrounds": {
            "total_size_gb": 0,
            "file_count": 0,
            "files": [],
            "warnings": []
        },
        "output_reels": {
            "total_size_gb": 0,
            "file_count": 0,
            "files": [],
            "warnings": []
        },
        "temp_audio": {
            "total_size_mb": 0,
            "file_count": 0,
            "warnings": []
        }
    }
    
    # Check backgrounds directory
    if os.path.exists(config.BACKGROUNDS_DIR):
        bg_size = get_directory_size_gb(config.BACKGROUNDS_DIR)
        report["backgrounds"]["total_size_gb"] = round(bg_size, 2)
        
        bg_files = list(Path(config.BACKGROUNDS_DIR).glob("*.*"))
        report["backgrounds"]["file_count"] = len(bg_files)
        
        for bg_file in bg_files:
            size_mb = get_file_size_mb(str(bg_file))
            report["backgrounds"]["files"].append({
                "name": bg_file.name,
                "size_mb": round(size_mb, 2)
            })
            
            # Check if individual file exceeds limit
            if size_mb > config.MAX_BACKGROUND_SIZE_MB:
                report["backgrounds"]["warnings"].append(
                    f"⚠️  {bg_file.name} is {round(size_mb, 2)}MB (limit: {config.MAX_BACKGROUND_SIZE_MB}MB)"
                )
        
        # Check total backgrounds size
        if bg_size > config.WARN_TOTAL_BACKGROUNDS_GB:
            report["backgrounds"]["warnings"].append(
                f"⚠️  Total backgrounds folder is {round(bg_size, 2)}GB (warning threshold: {config.WARN_TOTAL_BACKGROUNDS_GB}GB)"
            )
    
    # Check output reels directory
    if os.path.exists(config.OUTPUT_DIR):
        output_size = get_directory_size_gb(config.OUTPUT_DIR)
        report["output_reels"]["total_size_gb"] = round(output_size, 2)
        
        reel_files = list(Path(config.OUTPUT_DIR).glob("*.mp4"))
        report["output_reels"]["file_count"] = len(reel_files)
        
        for reel_file in reel_files:
            size_mb = get_file_size_mb(str(reel_file))
            report["output_reels"]["files"].append({
                "name": reel_file.name,
                "size_mb": round(size_mb, 2)
            })
            
            if size_mb > config.MAX_REEL_SIZE_MB:
                report["output_reels"]["warnings"].append(
                    f"⚠️  {reel_file.name} is {round(size_mb, 2)}MB (limit: {config.MAX_REEL_SIZE_MB}MB)"
                )
        
        if output_size > config.WARN_TOTAL_REELS_GB:
            report["output_reels"]["warnings"].append(
                f"⚠️  Total output folder is {round(output_size, 2)}GB (warning threshold: {config.WARN_TOTAL_REELS_GB}GB)"
            )
    
    # Check temp audio directory
    if os.path.exists(config.TEMP_AUDIO_DIR):
        temp_size_bytes = sum(
            os.path.getsize(os.path.join(config.TEMP_AUDIO_DIR, f))
            for f in os.listdir(config.TEMP_AUDIO_DIR)
            if os.path.isfile(os.path.join(config.TEMP_AUDIO_DIR, f))
        )
        temp_size_mb = temp_size_bytes / (1024 * 1024)
        report["temp_audio"]["total_size_mb"] = round(temp_size_mb, 2)
        report["temp_audio"]["file_count"] = len(os.listdir(config.TEMP_AUDIO_DIR))
        
        if temp_size_mb > 100:  # Warn if temp audio exceeds 100MB
            report["temp_audio"]["warnings"].append(
                f"⚠️  Temp audio folder is {round(temp_size_mb, 2)}MB. Consider cleaning up."
            )
    
    return report


def print_storage_report():
    """Print formatted storage report to console"""
    report = get_storage_report()
    
    print("\n" + "="*60)
    print("📊 STORAGE REPORT")
    print("="*60)
    
    print(f"\n📁 Background Videos:")
    print(f"   Total Size: {report['backgrounds']['total_size_gb']} GB")
    print(f"   File Count: {report['backgrounds']['file_count']}")
    if report['backgrounds']['warnings']:
        for warning in report['backgrounds']['warnings']:
            print(f"   {warning}")
    
    print(f"\n🎬 Generated Reels:")
    print(f"   Total Size: {report['output_reels']['total_size_gb']} GB")
    print(f"   File Count: {report['output_reels']['file_count']}")
    if report['output_reels']['warnings']:
        for warning in report['output_reels']['warnings']:
            print(f"   {warning}")
    
    print(f"\n🔊 Temp Audio Files:")
    print(f"   Total Size: {report['temp_audio']['total_size_mb']} MB")
    print(f"   File Count: {report['temp_audio']['file_count']}")
    if report['temp_audio']['warnings']:
        for warning in report['temp_audio']['warnings']:
            print(f"   {warning}")
    
    print("\n" + "="*60)
    print("💾 File Size Limits:")
    print("="*60)
    print(f"   Max Background Video: {config.MAX_BACKGROUND_SIZE_MB} MB")
    print(f"   Max Generated Reel: {config.MAX_REEL_SIZE_MB} MB")
    print(f"   Max Audio File: {config.MAX_AUDIO_SIZE_MB} MB")
    print(f"   Warn Backgrounds Total: {config.WARN_TOTAL_BACKGROUNDS_GB} GB")
    print(f"   Warn Reels Total: {config.WARN_TOTAL_REELS_GB} GB")
    print("="*60 + "\n")


def cleanup_temp_audio():
    """Remove all temporary audio files"""
    if os.path.exists(config.TEMP_AUDIO_DIR):
        count = 0
        for filename in os.listdir(config.TEMP_AUDIO_DIR):
            filepath = os.path.join(config.TEMP_AUDIO_DIR, filename)
            try:
                os.remove(filepath)
                count += 1
            except Exception as e:
                print(f"Error removing {filename}: {e}")
        print(f"🧹 Cleaned up {count} temporary audio files")


if __name__ == "__main__":
    print_storage_report()
