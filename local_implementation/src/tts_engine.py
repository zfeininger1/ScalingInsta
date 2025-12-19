"""
Text-to-Speech engine using ElevenLabs (Premium Quality)
Generates natural-sounding voice audio from scripts
"""

import os
from typing import Optional
import config
from storage_monitor import get_file_size_mb


def generate_tts(
    text: str,
    output_path: str,
    voice: str = None,
    lang: str = 'en',
    slow: bool = False
) -> str:
    """
    Generate TTS audio file using ElevenLabs API
    
    Args:
        text: Script text to convert to speech
        output_path: Path to save audio file (MP3)
        voice: Voice ID (defaults to config.ELEVENLABS_VOICE_ID)
        lang: Language code (not used, kept for compatibility)
        slow: Slower speech speed (not used, kept for compatibility)
    
    Returns:
        Path to generated audio file
    """
    try:
        from elevenlabs.client import ElevenLabs
        
        # Initialize client
        client = ElevenLabs(api_key=config.ELEVENLABS_API_KEY)
        
        # Use specified voice or default from config
        voice_id = voice if voice else config.ELEVENLABS_VOICE_ID
        
        print(f"🎤 Generating high-quality voice with ElevenLabs...")
        
        # Generate audio using ElevenLabs
        audio_generator = client.text_to_speech.convert(
            voice_id=voice_id,
            text=text,
            model_id="eleven_turbo_v2_5"  # Free tier compatible model
        )
        
        # Save audio file
        with open(output_path, 'wb') as f:
            for chunk in audio_generator:
                f.write(chunk)
        
        # Check file size
        file_size = get_file_size_mb(output_path)
        print(f"   ✅ Audio generated ({file_size:.2f} MB)")
        
        if file_size > config.MAX_AUDIO_SIZE_MB:
            print(f"   ⚠️  Audio file size: {file_size:.2f}MB (exceeds {config.MAX_AUDIO_SIZE_MB}MB limit)")
        
        return output_path
    
    except Exception as e:
        print(f"❌ ElevenLabs TTS Error: {e}")
        print("📢 Falling back to gTTS...")
        return _generate_gtts_fallback(text, output_path, lang, slow)


def _generate_gtts_fallback(text: str, output_path: str, lang: str = 'en', slow: bool = False) -> str:
    """Fallback to gTTS if ElevenLabs fails"""
    try:
        from gtts import gTTS
        print("🔄 Using gTTS fallback...")
        tts = gTTS(text=text, lang=lang, slow=slow)
        tts.save(output_path)
        return output_path
    except Exception as e:
        print(f"❌ gTTS also failed: {e}")
        raise


def generate_multiple_tts(scripts: list, output_dir: str = None) -> list:
    """
    Generate multiple TTS files
    
    Args:
        scripts: List of (text, identifier) tuples
        output_dir: Directory to save files (defaults to temp_audio)
    
    Returns:
        List of output file paths
    """
    if output_dir is None:
        output_dir = config.TEMP_AUDIO_DIR
    
    output_paths = []
    
    for i, (text, _) in enumerate(scripts):
        output_path = os.path.join(output_dir, f"audio_{i}.mp3")
        generate_tts(text, output_path)
        output_paths.append(output_path)
    
    return output_paths


def get_audio_duration(audio_path: str) -> float:
    """
    Get duration of audio file
    
    Args:
        audio_path: Path to audio file
    
    Returns:
        Duration in seconds
    """
    from moviepy.editor import AudioFileClip
    audio = AudioFileClip(audio_path)
    duration = audio.duration
    audio.close()
    return duration


def get_character_usage(text: str) -> int:
    """
    Get character count for ElevenLabs usage tracking
    
    Args:
        text: Text to be converted to speech
    
    Returns:
        Number of characters
    """
    return len(text)


if __name__ == "__main__":
    # Test ElevenLabs TTS generation
    print("Testing ElevenLabs TTS generation...\n")
    
    test_text = "This is a test of the ElevenLabs text to speech system. The voice should sound incredibly natural and human-like, with proper intonation and emotion. This is a huge upgrade from the previous robotic voices!"
    
    output_path = os.path.join(config.TEMP_AUDIO_DIR, "test_elevenlabs.mp3")
    
    print(f"Generating TTS for: {test_text[:50]}...")
    print(f"Character count: {get_character_usage(test_text)}")
    
    result = generate_tts(test_text, output_path)
    
    print(f"\n✅ Generated: {result}")
    print(f"📊 File size: {get_file_size_mb(result):.2f} MB")
    
    if os.path.exists(result):
        duration = get_audio_duration(result)
        print(f"⏱️  Duration: {duration:.2f} seconds")
        print(f"\n🎧 Play the audio file to hear the quality!")
        print(f"💡 This should sound MUCH more natural than gTTS!")
