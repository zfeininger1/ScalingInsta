"""
Video assembly pipeline
Combines background video, audio, and text overlays into Instagram-ready reels
"""

import os
import random
from pathlib import Path
from typing import Optional, List
from moviepy.editor import (
    VideoFileClip,
    AudioFileClip,
    ImageClip,
    CompositeVideoClip,
    concatenate_videoclips
)
from moviepy.video.fx import resize
import config
from storage_monitor import get_file_size_mb


def get_background_videos() -> List[str]:
    """Get list of available background videos"""
    backgrounds = []
    if os.path.exists(config.BACKGROUNDS_DIR):
        for ext in ['*.mp4', '*.mov', '*.avi', '*.mkv']:
            backgrounds.extend(Path(config.BACKGROUNDS_DIR).glob(ext))
    return [str(bg) for bg in backgrounds]


def create_text_clip(text: str, duration: float, position: str = 'center') -> 'ImageClip':
    """
    Create text overlay using PIL (no ImageMagick required)
    
    Args:
        text: Text to display
        duration: Duration in seconds
        position: Position on screen ('center', 'top', 'bottom')
    
    Returns:
        ImageClip object with text
    """
    from moviepy.editor import ImageClip
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np
    
    # Better word wrapping - use character limit per line
    words = text.split()
    lines = []
    current_line = []
    current_length = 0
    max_chars_per_line = 28  # Reduced for 85px font to prevent overflow
    
    for word in words:
        # Check if adding this word would exceed limit
        test_length = current_length + len(word) + (1 if current_line else 0)
        if test_length > max_chars_per_line and current_line:
            lines.append(' '.join(current_line))
            current_line = [word]
            current_length = len(word)
        else:
            current_line.append(word)
            current_length = test_length
    
    if current_line:
        lines.append(' '.join(current_line))
    
    final_text = '\n'.join(lines)
    
    # Create image with PIL - match video dimensions for no scaling
    img_width = 1080  # Match video width to prevent scaling down
    img_height = 1600  # Increased height for larger text
    
    # Create transparent image
    img = Image.new('RGBA', (img_width, img_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Try modern fonts first, with better fallbacks
    font = None
    font_size = 85  # Optimal size: readable but not overwhelming
    print(f"   📝 Text rendering: font_size={font_size}px, canvas={img_width}x{img_height}")
    
    # Linux font paths (Amazon Linux in Lambda container)
    font_paths = [
        "/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf",  # Liberation Sans Bold
        "/usr/share/fonts/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",  # DejaVu Sans Bold
        "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/urw-base35/NimbusSans-Bold.otf",  # Nimbus Sans (URW)
        "/usr/share/fonts/default/Type1/n019004l.pfb",  # Nimbus Sans Bold (Type1)
    ]
    
    font_loaded = False
    for font_path in font_paths:
        try:
            font = ImageFont.truetype(font_path, font_size)
            print(f"      ✅ Loaded font: {font_path.split('/')[-1]} at {font_size}px")
            font_loaded = True
            break
        except Exception as e:
            continue
    
    if not font_loaded:
        print(f"      ⚠️ WARNING: Could not load TrueType font, falling back to default (will be tiny!)")
        font = ImageFont.load_default()
    
    # Calculate text bounding box
    bbox = draw.multiline_textbbox((0, 0), final_text, font=font, align='center', spacing=8)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    # Ensure text fits within bounds
    if text_width > img_width - 40:  # Leave 20px margin on each side
        # Text is too wide, need to resize or rewrap
        # For now, just center it and let it flow
        pass
    
    # Center text in image
    text_x = (img_width - text_width) // 2
    text_y = (img_height - text_height) // 2
    
    # Draw text with stroke (outline) - slightly thicker for better readability
    stroke_width = 4  # Increased from 3
    
    # Draw stroke
    for adj_x in range(-stroke_width, stroke_width + 1):
        for adj_y in range(-stroke_width, stroke_width + 1):
            draw.multiline_text(
                (text_x + adj_x, text_y + adj_y),
                final_text,
                font=font,
                fill=config.TEXT_STROKE_COLOR,
                align='center',
                spacing=8  # Add line spacing
            )
    
    # Draw main text
    draw.multiline_text(
        (text_x, text_y),
        final_text,
        font=font,
        fill=config.TEXT_COLOR,
        align='center',
        spacing=8  # Add line spacing
    )
    
    # Convert PIL image to numpy array for MoviePy
    img_array = np.array(img)
    
    # Create ImageClip
    img_clip = ImageClip(img_array, duration=duration)
    
    # Set position with safe margins
    if position == 'center':
        img_clip = img_clip.set_position('center')
    elif position == 'top':
        img_clip = img_clip.set_position(('center', 100))  # More margin from top
    elif position == 'bottom':
        img_clip = img_clip.set_position(('center', config.VIDEO_HEIGHT - 400))  # More margin from bottom
    
    return img_clip


def create_emphasized_text_clip(text: str, duration: float, position: str = 'center') -> 'ImageClip':
    """
    Create text overlay with EMPHASIZED keywords (bold + color)
    Keywords like numbers, facts, and important words are highlighted
    
    Args:
        text: Text to display
        duration: Duration in seconds
        position: Position on screen ('center', 'top', 'bottom')
    
    Returns:
        ImageClip object with emphasized text
    """
    from moviepy.editor import ImageClip
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np
    import re
    
    # Identify keywords to emphasize - dynamic patterns for any animal/science fact
    # Focus on numbers, percentages, and impactful scientific words
    emphasis_patterns = [
        r'\b\d+%',  # Percentages (98%, 50%)
        r'\b\d+\b',  # Any numbers (9, 100, 1000)
        r'\b(hundred|thousand|million|billion)\b',  # Large quantities
        r'\b(unique|incredible|amazing|extraordinary|remarkable)\b',  # Impactful adjectives
        r'\b(DNA|genes?|brains?|hearts?)\b',  # Scientific terms
        r'\b(only|never|always|most|largest|smallest|fastest|slowest)\b',  # Superlatives
    ]
    
    # Wrap text with tighter limits for larger font
    words = text.split()
    max_chars_per_line = 28  # Reduced for 85px font to prevent overflow
    lines = []
    current_line = []
    current_length = 0
    
    for word in words:
        test_length = current_length + len(word) + (1 if current_line else 0)
        if test_length > max_chars_per_line and current_line:
            lines.append(' '.join(current_line))
            current_line = [word]
            current_length = len(word)
        else:
            current_line.append(word)
            current_length = test_length
    
    if current_line:
        lines.append(' '.join(current_line))
    
    # Create image - match video dimensions
    img_width = 1080  # Match video width to prevent scaling down
    img_height = 1600  # Increased height for larger text
    img = Image.new('RGBA', (img_width, img_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Load fonts
    font_size = 85  # Optimal size: readable but not overwhelming
    print(f"   📝 Emphasized text: font_size={font_size}px, canvas={img_width}x{img_height}")
    # Linux font paths (Amazon Linux in Lambda container)
    font_paths = [
        "/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf",
        "/usr/share/fonts/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/urw-base35/NimbusSans-Bold.otf",
        "/usr/share/fonts/default/Type1/n019004l.pfb",
    ]
    
    regular_font = None
    bold_font = None
    
    # Try to load regular font
    for font_path in font_paths:
        try:
            regular_font = ImageFont.truetype(font_path, font_size)
            print(f"      ✅ Loaded regular font: {font_path.split('/')[-1]}")
            break
        except:
            continue
    
    # Try to load bold font (larger for emphasis)
    bold_font_paths = [
        "/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf",
        "/usr/share/fonts/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/urw-base35/NimbusSans-Bold.otf",
    ]
    
    for font_path in bold_font_paths:
        try:
            bold_font = ImageFont.truetype(font_path, font_size + 10)  # Slightly larger
            print(f"      ✅ Loaded bold font: {font_path.split('/')[-1]}")
            break
        except:
            continue
    
    # Fallback
    if regular_font is None:
        regular_font = ImageFont.load_default()
    if bold_font is None:
        bold_font = regular_font
    
    # Calculate total text height
    line_height = font_size + 20
    total_height = len(lines) * line_height
    start_y = (img_height - total_height) // 2
    
    # Define colors
    regular_color = (255, 255, 255, 255)  # White
    emphasis_color = (255, 215, 0, 255)  # Gold/Yellow for emphasis
    stroke_color = (0, 0, 0, 255)  # Black
    stroke_width = 4
    
    # Draw each line
    for line_idx, line in enumerate(lines):
        y_pos = start_y + (line_idx * line_height)
        
        # Check if any word in this line should be emphasized
        emphasized_words = set()
        for pattern in emphasis_patterns:
            for match in re.finditer(pattern, line.lower()):
                # Find the actual word boundaries
                word_start = match.start()
                word_end = match.end()
                # Mark this word for emphasis
                emphasized_words.add((word_start, word_end))
        
        # If line has emphasized words, draw word by word
        if emphasized_words:
            # Calculate total width first for proper centering
            total_width = 0
            words = line.split()
            word_configs = []
            
            for word in words:
                # Check emphasis
                word_lower = word.lower().strip('.,!?;:')
                is_emphasized = any(
                    re.search(pattern, word_lower) 
                    for pattern in emphasis_patterns
                )
                font = bold_font if is_emphasized else regular_font
                color = emphasis_color if is_emphasized else regular_color
                
                # Measure
                bbox = draw.textbbox((0, 0), word + ' ', font=font)
                w = bbox[2] - bbox[0]
                total_width += w
                
                word_configs.append((word, font, color, w))
            
            # Start position
            x_offset = (img_width - total_width) // 2
            
            # Draw
            for word, font, color, w in word_configs:
                # Draw stroke
                for adj_x in range(-stroke_width, stroke_width + 1):
                    for adj_y in range(-stroke_width, stroke_width + 1):
                        draw.text((x_offset + adj_x, y_pos + adj_y), word + ' ', font=font, fill=stroke_color)
                
                # Draw main text
                draw.text((x_offset, y_pos), word + ' ', font=font, fill=color)
                
                x_offset += w
        else:
            # No emphasis needed, draw whole line centered
            bbox = draw.textbbox((0, 0), line, font=regular_font)
            text_width = bbox[2] - bbox[0]
            x_pos = (img_width - text_width) // 2
            
            # Draw stroke
            for adj_x in range(-stroke_width, stroke_width + 1):
                for adj_y in range(-stroke_width, stroke_width + 1):
                    draw.text((x_pos + adj_x, y_pos + adj_y), line, font=regular_font, fill=stroke_color)
            
            # Draw main text
            draw.text((x_pos, y_pos), line, font=regular_font, fill=regular_color)
    
    # Convert to ImageClip
    img_array = np.array(img)
    img_clip = ImageClip(img_array, duration=duration)
    
    # Set position
    if position == 'center':
        img_clip = img_clip.set_position('center')
    elif position == 'top':
        img_clip = img_clip.set_position(('center', 100))
    elif position == 'bottom':
        img_clip = img_clip.set_position(('center', config.VIDEO_HEIGHT - 400))
    
    return img_clip


def split_into_segments(text: str) -> List[str]:
    """
    Split script text into SHORT segments for dynamic, fast-paced display
    Keeps viewer attention with frequent text changes
    
    Args:
        text: Full script text
    
    Returns:
        List of SHORT text segments (1-3 words each)
    """
    import re
    
    # First, split by major punctuation
    sentences = re.split(r'([.!?]+\s+)', text)
    
    # Rejoin punctuation with sentences
    full_sentences = []
    temp = ""
    for i, part in enumerate(sentences):
        if re.match(r'[.!?]+\s+', part):
            temp += part.strip()
            if temp:
                full_sentences.append(temp)
                temp = ""
        else:
            temp += part
    if temp.strip():
        full_sentences.append(temp.strip())
    
    # Now split each sentence into SHORT chunks
    segments = []
    for sentence in full_sentences:
        # Split on commas, dashes, and conjunctions for micro-segments
        parts = re.split(r'(\s*,\s*|\s*-\s*|\s+and\s+|\s+but\s+|\s+or\s+|\s+because\s+)', sentence)
        
        current_chunk = ""
        word_count = 0
        
        for part in parts:
            # Check if it's a separator
            if re.match(r'\s*,\s*|\s*-\s*|\s+and\s+|\s+but\s+|\s+or\s+|\s+because\s+', part):
                # Add separator to current chunk and save
                if current_chunk:
                    current_chunk += part
                    segments.append(current_chunk.strip())
                    current_chunk = ""
                    word_count = 0
            else:
                # Add words, but keep chunks SHORT (1-3 words max)
                words = part.split()
                for word in words:
                    current_chunk += (' ' if current_chunk else '') + word
                    word_count += 1
                    
                    # Force split after 2-3 words to keep it snappy
                    if word_count >= 3:
                        segments.append(current_chunk.strip())
                        current_chunk = ""
                        word_count = 0
        
        # Add any remaining chunk
        if current_chunk.strip():
            segments.append(current_chunk.strip())
    
    return [s for s in segments if s]  # Remove empty strings


def estimate_segment_timings(segments: List[str], total_duration: float) -> List[tuple]:
    """
    Estimate start and end times for each text segment
    Distributes time proportionally based on word count
    
    Args:
        segments: List of text segments
        total_duration: Total audio duration in seconds
    
    Returns:
        List of (text, start_time, end_time) tuples
    """
    # Count words in each segment
    word_counts = [len(seg.split()) for seg in segments]
    total_words = sum(word_counts)
    
    # Calculate time per segment proportional to word count
    timings = []
    current_time = 0.0
    
    for i, (seg, word_count) in enumerate(zip(segments, word_counts)):
        # Calculate segment duration
        segment_duration = (word_count / total_words) * total_duration
        
        # Add a small overlap between segments for smoother transitions
        overlap = 0.1 if i < len(segments) - 1 else 0  # Reduced from 0.2s
        
        start_time = current_time
        end_time = current_time + segment_duration + overlap
        
        timings.append((seg, start_time, end_time))
        current_time += segment_duration
    
    return timings


def create_dynamic_text_overlay(script_text: str, duration: float, position: str = 'center', audio_path: str = None) -> CompositeVideoClip:
    """
    Create dynamic text overlay with segments appearing in sync with speech
    
    Args:
        script_text: Full script text
        duration: Total video duration
        position: Position of text on screen
        audio_path: Path to audio file for precise timing (optional)
    
    Returns:
        List of timed text clips
    """
    # Split text into segments
    segments = split_into_segments(script_text)
    
    # Calculate timings using REAL audio timestamps if available
    # Skip Whisper if DISABLE_WHISPER env var is set (Lambda environment)
    use_whisper = audio_path and os.path.exists(audio_path) and not os.environ.get('DISABLE_WHISPER')
    
    if use_whisper:
        print(f"   🎯 Using Whisper for precise audio-synced timing...")
        from audio_aligner import get_segment_timings
        timings = get_segment_timings(audio_path, segments)
    else:
        # Fallback to estimation
        if os.environ.get('DISABLE_WHISPER'):
            print(f"   ⚙️  Using estimated timing (Whisper disabled in Lambda)...")
        else:
            print(f"   ⚙️  Using estimated timing (no audio path provided)...")
        timings = estimate_segment_timings(segments, duration)
    
    # Create text clips for each segment
    text_clips = []
    for i, (segment_text, start_time, end_time) in enumerate(timings):
        segment_duration = end_time - start_time
        
        # Create EMPHASIZED clip for this segment
        clip = create_emphasized_text_clip(segment_text, segment_duration, position)
        
        # Set the timing
        clip = clip.set_start(start_time)
        
        # Smoother fade transitions
        if len(timings) > 1:
            # Shorter, smoother fades
            fade_duration = 0.15  # Reduced from 0.2s for smoother feel
            clip = clip.crossfadein(fade_duration).crossfadeout(fade_duration)
        
        text_clips.append(clip)
    
    # Return list of text clips (not composite - that's done in create_reel)
    return text_clips


def create_reel(
    script_text: str,
    audio_path: str,
    output_path: str,
    background_video: Optional[str] = None,
    text_position: str = 'center',
    use_dynamic_text: bool = False,
    background_music_path: Optional[str] = None
) -> str:
    """
    Create Instagram reel from components
    
    Args:
        script_text: Text to display
        audio_path: Path to audio file
        output_path: Path to save output video
        background_video: Path to background video (random if None)
        text_position: Position of text overlay
        use_dynamic_text: If True, use dynamic text sync; if False, use static text
    
    Returns:
        Path to generated video
    
    File Size: Output typically 5-15 MB depending on duration
    """
    print(f"\n🎬 Creating reel...")
    print(f"   Script: {script_text[:50]}...")
    
    # 1. Load audio
    audio = AudioFileClip(audio_path)
    duration = audio.duration
    print(f"   ⏱️  Duration: {duration:.2f} seconds")
    
    # 2. Select and load background video
    if background_video is None:
        backgrounds = get_background_videos()
        if not backgrounds:
            raise FileNotFoundError(
                f"No background videos found in {config.BACKGROUNDS_DIR}\n"
                "Please add some background videos first!"
            )
        background_video = random.choice(backgrounds)
    
    print(f"   📁 Background: {os.path.basename(background_video)}")
    
    bg_video = VideoFileClip(background_video)
    
    # 3. Select random portion of background if it's longer than needed
    if bg_video.duration > duration:
        max_start = bg_video.duration - duration
        start_time = random.uniform(0, max_start)
        bg_video = bg_video.subclip(start_time, start_time + duration)
    else:
        # Loop video if it's shorter than audio
        loops_needed = int(duration / bg_video.duration) + 1
        bg_video = concatenate_videoclips([bg_video] * loops_needed)
        bg_video = bg_video.subclip(0, duration)
    
    # 4. Resize to Instagram format (9:16, 1080x1920)
    # First resize to correct height
    bg_video = bg_video.resize(height=config.VIDEO_HEIGHT)
    
    # Then crop to correct width (center crop)
    if bg_video.w > config.VIDEO_WIDTH:
        x_center = bg_video.w / 2
        bg_video = bg_video.crop(
            x_center=x_center,
            width=config.VIDEO_WIDTH,
            height=config.VIDEO_HEIGHT
        )
    elif bg_video.w < config.VIDEO_WIDTH:
        # If video is narrower, resize by width instead
        bg_video = bg_video.resize(width=config.VIDEO_WIDTH)
        # Crop height if needed
        if bg_video.h > config.VIDEO_HEIGHT:
            y_center = bg_video.h / 2
            bg_video = bg_video.crop(
                y_center=y_center,
                width=config.VIDEO_WIDTH,
                height=config.VIDEO_HEIGHT
            )
    
    # 5. Create text overlay
    if use_dynamic_text:
        print(f"   ✍️  Adding dynamic text overlay...")
        txt_clips = create_dynamic_text_overlay(script_text, duration, text_position, audio_path)
        # 6. Composite video with multiple text clips
        video = CompositeVideoClip([bg_video] + txt_clips)
    else:
        print(f"   ✍️  Adding text overlay...")
        txt_clip = create_text_clip(script_text, duration, text_position)
        # 6. Composite video
        video = CompositeVideoClip([bg_video, txt_clip])
    
    # Mix audio (Voice + Background Music)
    # Prioritize explicitly passed music path, fall back to config directory
    if background_music_path and os.path.exists(background_music_path):
        bg_music_path = background_music_path
    else:
        bg_music_path = os.path.join(config.MUSIC_DIR, "background_music.mp3")
    
    if os.path.exists(bg_music_path):
        print(f"   🎵 Adding background music...")
        from moviepy.editor import CompositeAudioClip
        from moviepy.audio.fx.all import audio_loop, volumex
        
        # Load music
        music = AudioFileClip(bg_music_path)
        
        # Loop if needed
        if music.duration < duration:
            # Calculate how many times to loop
            n_loops = int(duration / music.duration) + 1
            music = music.fx(audio_loop, duration=duration)
        else:
            # Trim to duration
            music = music.subclip(0, duration)
            
        # Lower volume (15% of original)
        music = music.volumex(0.15)
        
        # Mix with voice
        final_audio = CompositeAudioClip([audio, music])
        video = video.set_audio(final_audio)
    else:
        video = video.set_audio(audio)
    
    # 7. Export
    print(f"   💾 Exporting to {os.path.basename(output_path)}...")
    video.write_videofile(
        output_path,
        fps=config.VIDEO_FPS,
        codec='libx264',
        audio_codec='aac',
        preset='slow',
        bitrate='4000k',  # Increased to 4000k to fix "foggy" output quality
        logger=None  # Suppress moviepy logs
    )
    
    # 8. Clean up
    audio.close()
    bg_video.close()
    video.close()
    
    # 9. Check file size
    file_size = get_file_size_mb(output_path)
    print(f"   ✅ Complete! File size: {file_size:.2f} MB")
    
    if file_size > config.MAX_REEL_SIZE_MB:
        print(f"   ⚠️  Warning: Video exceeds {config.MAX_REEL_SIZE_MB}MB limit")
    
    return output_path


def batch_create_reels(
    scripts_and_audio: List[tuple],
    output_dir: str = None
) -> List[str]:
    """
    Create multiple reels in batch
    
    Args:
        scripts_and_audio: List of (script_text, audio_path) tuples
        output_dir: Output directory (defaults to config.OUTPUT_DIR)
    
    Returns:
        List of output file paths
    """
    if output_dir is None:
        output_dir = config.OUTPUT_DIR
    
    output_paths = []
    
    for i, (script, audio_path) in enumerate(scripts_and_audio):
        output_path = os.path.join(output_dir, f"reel_{i:03d}.mp4")
        create_reel(script, audio_path, output_path)
        output_paths.append(output_path)
    
    return output_paths


if __name__ == "__main__":
    print("Video assembly module loaded")
    print(f"Background videos available: {len(get_background_videos())}")
