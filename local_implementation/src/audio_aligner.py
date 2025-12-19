"""
Audio alignment module
Extracts word-level timestamps from audio files using Whisper speech recognition
"""

import os
import whisper_timestamped as whisper
from typing import List, Tuple
import re


def extract_word_timestamps(audio_path: str, script_text: str = None) -> List[Tuple[str, float, float]]:
    """
    Extract word-level timestamps from audio using Whisper
    
    Args:
        audio_path: Path to audio file
        script_text: Optional script text for validation (not used for transcription)
    
    Returns:
        List of (word, start_time, end_time) tuples
    """
    print(f"\n🎯 Extracting word-level timestamps from audio...")
    print(f"   Audio: {os.path.basename(audio_path)}")
    
    # Load Whisper model (cached after first download)
    print(f"   Loading Whisper model...")
    model = whisper.load_model("base", device="cpu")
    
    # Transcribe audio with word-level timestamps
    print(f"   Transcribing audio (this may take 30-60 seconds)...")
    audio = whisper.load_audio(audio_path)
    result = whisper.transcribe(model, audio, language="en")
    
    # Extract word timestamps
    word_timestamps = []
    for segment in result["segments"]:
        for word_info in segment.get("words", []):
            word = word_info["text"].strip()
            start = word_info["start"]
            end = word_info["end"]
            word_timestamps.append((word, start, end))
    
    print(f"   ✅ Extracted {len(word_timestamps)} word timestamps")
    
    # Show first few words for debugging
    if word_timestamps:
        print(f"\n   Preview (first 10 words):")
        for i, (word, start, end) in enumerate(word_timestamps[:10]):
            print(f"      [{start:.2f}s - {end:.2f}s] {word}")
    
    return word_timestamps


def normalize_text(text: str) -> str:
    """
    Normalize text for matching (lowercase, remove ALL punctuation and special chars)
    
    Args:
        text: Text to normalize
    
    Returns:
        Normalized text with only alphanumeric characters and spaces
    """
    # Convert to lowercase
    text = text.lower()
    # Remove ALL punctuation and special characters, keep only letters, numbers, and spaces
    text = re.sub(r'[^a-z0-9\s]', '', text)
    # Collapse multiple spaces
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def map_segments_to_timestamps(
    segments: List[str], 
    word_timestamps: List[Tuple[str, float, float]]
) -> List[Tuple[str, float, float]]:
    """
    Map text segments to word timestamps
    
    Args:
        segments: List of text segments to display
        word_timestamps: List of (word, start, end) from Whisper
    
    Returns:
        List of (segment_text, start_time, end_time) tuples
    """
    print(f"\n🔗 Mapping {len(segments)} segments to word timestamps...")
    
    segment_timings = []
    word_index = 0
    search_window = 30  # Only search next 30 words to prevent jumping too far
    
    for segment in segments:
        # Normalize segment for matching
        segment_words = normalize_text(segment).split()
        
        if not segment_words:
            continue
        
        # Find start time of first word in segment
        segment_start = None
        segment_end = None
        matched_words = 0
        
        # Try to match segment words with transcript words
        for seg_word in segment_words:
            # Search for matching word in transcript within window
            found = False
            search_end = min(word_index + search_window, len(word_timestamps))
            
            for i in range(word_index, search_end):
                transcript_word = normalize_text(word_timestamps[i][0])
                
                # Check for match - be stricter with short words
                is_match = False
                if seg_word == transcript_word:
                    is_match = True
                elif len(seg_word) > 3 and len(transcript_word) > 3:
                    # Only allow substring matching for longer words
                    if seg_word in transcript_word or transcript_word in seg_word:
                        is_match = True
                
                if is_match:
                    if segment_start is None:
                        segment_start = word_timestamps[i][1]  # start time
                    segment_end = word_timestamps[i][2]  # end time
                    word_index = i + 1
                    matched_words += 1
                    found = True
                    break
            
            if not found:
                # Word not found, skip it
                pass
        
        # If we matched at least some words, use those timings
        if segment_start is not None and segment_end is not None:
            # Add small overlap for smoother transitions
            overlap = 0.1
            segment_timings.append((segment, segment_start, segment_end + overlap))
        else:
            # Fallback: use previous segment's end time or 0
            if segment_timings:
                prev_end = segment_timings[-1][2]
                segment_timings.append((segment, prev_end, prev_end + 1.0))
            else:
                segment_timings.append((segment, 0.0, 1.0))
            print(f"   ⚠️  Could not match segment: '{segment[:50]}...'")
    
    print(f"   ✅ Mapped {len(segment_timings)} segments")
    return segment_timings


def get_segment_timings(
    audio_path: str, 
    segments: List[str]
) -> List[Tuple[str, float, float]]:
    """
    Main function to get precise segment timings from audio
    
    Args:
        audio_path: Path to audio file
        segments: List of text segments
    
    Returns:
        List of (segment_text, start_time, end_time) tuples
    """
    # Extract word timestamps from audio
    word_timestamps = extract_word_timestamps(audio_path)
    
    # Map segments to timestamps
    segment_timings = map_segments_to_timestamps(segments, word_timestamps)
    
    return segment_timings


if __name__ == "__main__":
    # Test the audio alignment
    import config
    
    print("\n" + "="*70)
    print("🎯 AUDIO ALIGNMENT TEST")
    print("="*70)
    
    # Test with octopuses audio
    audio_path = os.path.join(config.AUDIO_DIR, "animal_octopuses.mp3")
    
    if not os.path.exists(audio_path):
        print(f"\n❌ Audio file not found: {audio_path}")
    else:
        # Test word extraction
        word_timestamps = extract_word_timestamps(audio_path)
        
        print(f"\n📊 Results:")
        print(f"   Total words: {len(word_timestamps)}")
        print(f"   Duration: {word_timestamps[-1][2]:.2f}s")
        
        # Test segment mapping
        test_segments = [
            "Fun Fact: Octopuses",
            "have nine brains.",
            "One main brain"
        ]
        
        segment_timings = map_segments_to_timestamps(test_segments, word_timestamps)
        
        print(f"\n   Segment timings:")
        for seg, start, end in segment_timings:
            print(f"      [{start:.2f}s - {end:.2f}s] {seg}")
        
        print("\n" + "="*70)
        print("✅ TEST COMPLETE")
        print("="*70 + "\n")
