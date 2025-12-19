"""
AWS Lambda wrapper for Video Assembler
Runs in a Docker container with full dependencies (FFmpeg, MoviePy, Whisper)
"""

import json
import boto3
import os
import sys
import tempfile
from datetime import datetime

# Add src to path so imports work
sys.path.insert(0, os.path.join(os.environ['LAMBDA_TASK_ROOT'], 'src'))

# Import existing video assembler logic
# We need to mock config paths since we're in Lambda
import config
from video_assembler import create_reel

# AWS clients
s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')

# Environment variables
S3_BUCKET = os.environ['S3_BUCKET_NAME']
DYNAMODB_TABLE = os.environ['DYNAMODB_TABLE_NAME']

# Configure Whisper to use /tmp for caching (Lambda writable directory)
os.environ['XDG_CACHE_HOME'] = '/tmp/.cache'
os.environ['TRANSFORMERS_CACHE'] = '/tmp/.cache/huggingface'
os.environ['TORCH_HOME'] = '/tmp/.cache/torch'
# Ensure cache directories exist
os.makedirs('/tmp/.cache/huggingface', exist_ok=True)
os.makedirs('/tmp/.cache/torch', exist_ok=True)

# Configure PATH and ffmpeg location explicitly
# In Lambda containers, ffmpeg is in /usr/bin
if '/usr/bin' not in os.environ.get('PATH', ''):
    os.environ['PATH'] = f"/usr/bin:{os.environ.get('PATH', '')}"

# Set explicit ffmpeg binary path for audio libraries
os.environ['IMAGEIO_FFMPEG_EXE'] = '/usr/bin/ffmpeg'
os.environ['FFMPEG_BINARY'] = '/usr/bin/ffmpeg'

# DISABLE Whisper in Lambda - use fallback estimation instead
# This avoids ffmpeg subprocess issues in the containerized environment
os.environ['DISABLE_WHISPER'] = '1'


def lambda_handler(event, context):
    """
    Main Lambda handler for video assembly
    """
    try:
        job_id = event.get('job_id')
        script_key = event.get('script_key')
        audio_key = event.get('audio_key')
        
        if not all([job_id, script_key, audio_key]):
            raise ValueError("Missing required fields: job_id, script_key, audio_key")
            
        print(f"🎬 Starting video assembly for Job: {job_id}")
        
        # Create temporary directory for processing
        with tempfile.TemporaryDirectory() as tmpdir:
            # Override config paths to use temp dir
            config.TEMP_DIR = tmpdir
            config.OUTPUT_DIR = tmpdir
            
            # Force MoviePy to use tmp directory for ALL temporary files
            os.environ['TMPDIR'] = tmpdir
            os.chdir(tmpdir)  # Change working directory to temp dir
            
            # 1. Download inputs
            local_script_path = os.path.join(tmpdir, 'script.txt')
            local_audio_path = os.path.join(tmpdir, 'audio.mp3')
            local_music_path = os.path.join(tmpdir, 'background_music.mp3')
            
            print(f"📥 Downloading inputs...")
            s3.download_file(S3_BUCKET, script_key, local_script_path)
            s3.download_file(S3_BUCKET, audio_key, local_audio_path)
            
            # Download background music (optional)
            music_available = False
            try:
                s3.download_file(S3_BUCKET, 'assets/music/background_music.mp3', local_music_path)
                music_available = True
                print(f"✅ Background music downloaded successfully")
            except Exception as e:
                print(f"⚠️ Could not download background music: {e}")
                local_music_path = None
            
            # 2. Read script text
            with open(local_script_path, 'r') as f:
                script_text = f.read()
            
            # 3. Process BOTH backgrounds (minecraft and satisfying)
            backgrounds = [
                ('backgrounds/minecraft.mp4', 'minecraft'),
                ('backgrounds/satisfying.mp4', 'satisfying')
            ]
            
            video_keys = []
            
            for bg_s3_key, bg_name in backgrounds:
                print(f"🔍 Processing {bg_name} background...")
                
                # Download background
                local_bg_path = os.path.join(tmpdir, f'background_{bg_name}.mp4')
                print(f"📥 Downloading background: {bg_s3_key}")
                s3.download_file(S3_BUCKET, bg_s3_key, local_bg_path)
                
                # Monkeypatch get_background_videos to return this specific background
                import video_assembler
                video_assembler.get_background_videos = lambda path=local_bg_path: [path]
                
                # Create output path
                output_filename = f"reel_{job_id}_{bg_name}.mp4"
                local_output_path = os.path.join(tmpdir, output_filename)
                
                print(f"🎥 Running MoviePy assembly for {bg_name} (this may take a few minutes)...")
                create_reel(
                    script_text=script_text,
                    audio_path=local_audio_path,
                    output_path=local_output_path,
                    use_dynamic_text=True,
                    background_music_path=local_music_path
                )
                
                # Upload to S3
                timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
                video_key = f"output_reels/reel_{timestamp}_{bg_name}.mp4"
                
                print(f"📤 Uploading {bg_name} video to {video_key}...")
                s3.upload_file(local_output_path, S3_BUCKET, video_key)
                video_keys.append(video_key)
                
                print(f"✅ {bg_name.capitalize()} video complete!")
                
                # Trigger YouTube uploader Lambda (async)
                print(f"🎬 Triggering YouTube upload for {bg_name}...")
                lambda_client = boto3.client('lambda')
                youtube_payload = {
                    'video_key': video_key,
                    'background_type': bg_name,
                    'job_id': job_id,
                    'script_key': script_key
                }
                lambda_client.invoke(
                    FunctionName='instagram-reel-youtube-uploader',
                    InvocationType='Event',  # Async invocation
                    Payload=json.dumps(youtube_payload)
                )
                print(f"✅ YouTube upload triggered for {bg_name}")
            
            # 4. Update DynamoDB with both video keys
            table = dynamodb.Table(DYNAMODB_TABLE)
            table.update_item(
                Key={'JobId': job_id},
                UpdateExpression='SET VideoKeyMinecraft = :vm, VideoKeySatisfying = :vs, #s = :s, UpdatedAt = :u',
                ExpressionAttributeNames={'#s': 'Status'},
                ExpressionAttributeValues={
                    ':vm': video_keys[0],
                    ':vs': video_keys[1],
                    ':s': 'VideoGenerated',
                    ':u': int(datetime.utcnow().timestamp())
                }
            )
            
            print("✅ Job Complete! Generated 2 videos (minecraft + satisfying)")
            return {
                'statusCode': 200,
                'body': json.dumps({
                    'job_id': job_id,
                    'video_key_minecraft': video_keys[0],
                    'video_key_satisfying': video_keys[1],
                    'message': 'Videos generated successfully'
                })
            }

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        # Log error to DynamoDB
        if 'job_id' in locals():
            try:
                table = dynamodb.Table(DYNAMODB_TABLE)
                table.update_item(
                    Key={'JobId': job_id},
                    UpdateExpression='SET ErrorMessage = :e, #s = :s',
                    ExpressionAttributeNames={'#s': 'Status'},
                    ExpressionAttributeValues={
                        ':e': str(e),
                        ':s': 'VideoGenerationFailed'
                    }
                )
            except:
                pass
                
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
