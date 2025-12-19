import json
import boto3
import os
import tempfile
import logging
from datetime import datetime
from main import YouTubeUploader

# AWS clients
s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')
secrets_manager = boto3.client('secretsmanager')

# Config
S3_BUCKET = os.environ.get('S3_BUCKET_NAME')
DYNAMODB_TABLE = os.environ.get('DYNAMODB_TABLE_NAME')
SECRET_NAME_CHANNEL_1 = os.environ.get('SECRET_NAME_CHANNEL_1', 'youtube-channel-1-cookies')
SECRET_NAME_CHANNEL_2 = os.environ.get('SECRET_NAME_CHANNEL_2', 'youtube-channel-2-cookies')
VIDEO_PRIVACY = os.environ.get('VIDEO_PRIVACY_STATUS', 'public')

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Configure environment for Lambda (writable /tmp)
os.environ['HOME'] = '/tmp'
os.environ['XDG_CACHE_HOME'] = '/tmp/.cache'

# Ensure directories exist
os.makedirs('/tmp/.cache', exist_ok=True)
os.makedirs('/tmp/.config', exist_ok=True)
os.makedirs('/tmp/.local', exist_ok=True)

def get_channel_secrets(secret_name):
    """Retrieve OAuth secrets from Secrets Manager"""
    try:
        response = secrets_manager.get_secret_value(SecretId=secret_name)
        if 'SecretString' in response:
            return json.loads(response['SecretString'])
        return json.loads(response['SecretBinary'])
    except Exception as e:
        logger.error(f"Failed to get secret {secret_name}: {e}")
        raise

def lambda_handler(event, context):
    """
    Event: {
        'video_key': str,
        'background_type': 'minecraft'|'satisfying',
        'job_id': str,
        'script_key': str (optional)
    }
    """
    uploader = None
    tmp_video_path = None
    
    try:
        video_key = event['video_key']
        bg_type = event['background_type']
        job_id = event['job_id']
        script_key = event.get('script_key')

        logger.info(f"Starting job {job_id} for {bg_type}")

        # 1. Determine Target Channel & Secret
        if bg_type == 'minecraft':
            secret_name = SECRET_NAME_CHANNEL_1
            db_field = 'YouTubeVideoIdMinecraft'
        else:
            secret_name = SECRET_NAME_CHANNEL_2
            db_field = 'YouTubeVideoIdSatisfying'

        # 2. Get Credentials
        creds = get_channel_secrets(secret_name)
        
        # Handle case where user pasted the JSON inside a list [] (common if replacing cookies)
        if isinstance(creds, list):
            logger.info("Credentials found in list format, using first item.")
            creds = creds[0]
        
        # 3. Download Video to /tmp
        tmp_video_path = f"/tmp/{os.path.basename(video_key)}"
        logger.info(f"Downloading {video_key} to {tmp_video_path}")
        s3.download_file(S3_BUCKET, video_key, tmp_video_path)

        # 4. Generate Metadata (Title/Desc)
        script_text = ""
        if script_key:
            try:
                obj = s3.get_object(Bucket=S3_BUCKET, Key=script_key)
                script_text = obj['Body'].read().decode('utf-8')
            except Exception as e:
                logger.warning(f"Could not read script: {e}")
        
        # Simple metadata generation
        title = f"Amazing {bg_type.capitalize()} Facts! #shorts"
        if "Fun Fact:" in script_text:
            # Try to grab the first sentence
            first_line = script_text.split('\n')[0].replace("Fun Fact:", "").strip()
            if len(first_line) > 5 and len(first_line) < 90:
                title = f"{first_line} #shorts"

        description = f"{script_text}\n\nSubscribe for more!\n#shorts #facts #{bg_type}"

        # 5. Run Uploader
        # Initialize with new OAuth signature
        uploader = YouTubeUploader(
            client_id=creds['client_id'],
            client_secret=creds['client_secret'],
            refresh_token=creds['refresh_token']
        )
        # Note: No explicit login() needed for API
        
        video_id = uploader.upload_video(
            tmp_video_path, 
            title, 
            description, 
            privacy=VIDEO_PRIVACY,
            tags=["shorts", "facts", bg_type]
        )

        # 6. Update DynamoDB
        table = dynamodb.Table(DYNAMODB_TABLE)
        
        # Check if both videos uploaded (logic copied from previous plan)
        current_job = table.get_item(Key={'JobId': job_id})
        existing_item = current_job.get('Item', {})
        
        update_expr = f'SET {db_field} = :vid, UpdatedAt = :u'
        expr_values = {
            ':vid': video_id,
            ':u': int(datetime.utcnow().timestamp())
        }
        
        # Check completion status
        other_field = 'YouTubeVideoIdSatisfying' if bg_type == 'minecraft' else 'YouTubeVideoIdMinecraft'
        if existing_item.get(other_field):
             update_expr += ', #s = :s'
             expr_values[':s'] = 'YouTubeUploaded'
             expr_names = {'#s': 'Status'}
        else:
             expr_names = None

        update_args = {
            'Key': {'JobId': job_id},
            'UpdateExpression': update_expr,
            'ExpressionAttributeValues': expr_values
        }
        if expr_names:
            update_args['ExpressionAttributeNames'] = expr_names
            
        table.update_item(**update_args)

        return {
            'statusCode': 200,
            'body': json.dumps({'video_id': video_id, 'status': 'uploaded'})
        }

    except Exception as e:
        logger.error(f"Lambda failed: {e}")
        # Log error to DB
        if 'job_id' in locals() and 'bg_type' in locals():
             try:
                 table = dynamodb.Table(DYNAMODB_TABLE)
                 table.update_item(
                    Key={'JobId': job_id},
                    UpdateExpression=f'SET YouTubeError{bg_type.capitalize()} = :e',
                    ExpressionAttributeValues={':e': str(e)}
                 )
             except Exception as dbe:
                 logger.error(f"Failed to log error to DynamoDB: {dbe}")

        raise e
    finally:
        if uploader:
            uploader.close()
        if tmp_video_path and os.path.exists(tmp_video_path):
            os.remove(tmp_video_path)
