import json
import boto3
import os
import contextlib
from datetime import datetime

# AWS clients
s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')
polly = boto3.client('polly')

# Environment variables
S3_BUCKET = os.environ['S3_BUCKET_NAME']
DYNAMODB_TABLE = os.environ['DYNAMODB_TABLE_NAME']

# AWS Polly Voice ID (Neural Engine for human-like quality)
# 'Matthew' is a popular male narrator voice. 'Joanna' is female.
POLLY_VOICE_ID = "Matthew"

def lambda_handler(event, context):
    """Minimal Lambda wrapper for AWS Polly Logic"""
    tmp_audio_path = None
    try:
        job_id = event['job_id']
        script_key = event['script_key']
        
        # Download script
        response = s3.get_object(Bucket=S3_BUCKET, Key=script_key)
        script_text = response['Body'].read().decode('utf-8')
        
        # Generate audio using AWS Polly
        response = polly.synthesize_speech(
            Text=script_text,
            OutputFormat='mp3',
            VoiceId=POLLY_VOICE_ID,
            Engine='neural' # Important for human-like quality
        )
        
        # Stream the audio stream from Polly directly to S3 (or save to tmp first)
        if "AudioStream" in response:
            # We'll save to tmp to be safe and consistent with previous flow
            tmp_audio_path = f"/tmp/{job_id}.mp3"
            with contextlib.closing(response["AudioStream"]) as stream:
                with open(tmp_audio_path, "wb") as file:
                    file.write(stream.read())
            
            # Read back for S3 upload
            with open(tmp_audio_path, 'rb') as f:
                audio_bytes = f.read()
                
            # Upload audio
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            audio_key = f"audio_files/audio_{timestamp}.mp3"
            s3.put_object(Bucket=S3_BUCKET, Key=audio_key, Body=audio_bytes)
            
            # Update DynamoDB
            table = dynamodb.Table(DYNAMODB_TABLE)
            table.update_item(
                Key={'JobId': job_id},
                UpdateExpression='SET AudioKey = :k, #s = :s',
                ExpressionAttributeNames={'#s': 'Status'},
                ExpressionAttributeValues={':k': audio_key, ':s': 'AudioGenerated'}
            )
            
            # Invoke video assembler Lambda
            print(f"🎬 Triggering video assembly for job {job_id}...")
            lambda_client = boto3.client('lambda')
            video_payload = {
                'job_id': job_id,
                'script_key': script_key,
                'audio_key': audio_key
            }
            lambda_client.invoke(
                FunctionName='instagram-reel-video-assembler',
                InvocationType='Event',  # Async invocation
                Payload=json.dumps(video_payload)
            )
            
            return {'statusCode': 200, 'body': json.dumps({'job_id': job_id, 'audio_key': audio_key})}
        else:
            raise Exception("Polly did not return an AudioStream")
    
    except Exception as e:
        print(f"❌ Error in audio generator: {e}")
        return {'statusCode': 500, 'body': json.dumps({'error': str(e)})}
    finally:
        if tmp_audio_path and os.path.exists(tmp_audio_path):
            os.remove(tmp_audio_path)
