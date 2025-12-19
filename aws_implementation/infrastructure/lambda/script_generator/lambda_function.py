"""
AWS Lambda adaptation of existing script_generator.py
Just adds S3 upload - logic stays the same
"""

import json
import boto3
import os
import random
import time
from datetime import datetime
from typing import Tuple

# Seed random with current time to ensure uniqueness across invocations
random.seed(time.time())

# AWS clients
s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')

# Environment variables
S3_BUCKET = os.environ['S3_BUCKET_NAME']
DYNAMODB_TABLE = os.environ['DYNAMODB_TABLE_NAME']
SECRET_NAME_OPENAI = os.environ.get('SECRET_NAME_OPENAI')

# Import DynamicScriptGenerator (uses OpenAI API)
try:
    from script_factory import DynamicScriptGenerator
except ImportError:
    # Fallback for local testing if path issues
    import sys
    sys.path.append(os.path.join(os.path.dirname(__file__), '../../../src'))
    from script_factory import DynamicScriptGenerator

def get_openai_api_key():
    """Retrieve OpenAI API key from Secrets Manager"""
    if not SECRET_NAME_OPENAI:
        print("⚠️ SECRET_NAME_OPENAI env var not set. Attempting to use env var OPENAI_API_KEY.")
        return os.environ.get('OPENAI_API_KEY')
        
    try:
        client = boto3.client('secretsmanager')
        response = client.get_secret_value(SecretId=SECRET_NAME_OPENAI)
        secret = json.loads(response['SecretString'])
        return secret.get('api_key')
    except Exception as e:
        print(f"❌ Error retrieving secret: {e}")
        # Fallback to env var if secret fails
        return os.environ.get('OPENAI_API_KEY')

def lambda_handler(event, context):
    """
    Lambda handler for script generation.
    Supports single script generation or batch generation of all scripts.
    Event payload:
    - {"action": "generate_all"} -> Generates scripts for ALL animals in DB
    - {"template_type": "..."} -> Generates one random script (legacy/default)
    """
    try:
        # Re-seed random on each invocation
        random.seed(time.time() * 1000 + id(event))
        
        # Initialize the dynamic generator with OpenAI API
        api_key = get_openai_api_key()
        if not api_key:
            raise ValueError("Could not retrieve OpenAI API key from Secrets Manager or Environment.")
            
        generator = DynamicScriptGenerator(api_key=api_key)
        action = event.get('action', 'single')
        
        if action == 'list_models':
            try:
                import google.generativeai as genai
                genai.configure(api_key=api_key)
                models = []
                for m in genai.list_models():
                    if 'generateContent' in m.supported_generation_methods:
                        models.append(m.name)
                return {
                    'statusCode': 200,
                    'body': json.dumps({'models': models})
                }
            except Exception as e:
                return {
                    'statusCode': 500,
                    'body': json.dumps({'error': str(e)})
                }
        
        results = []
        
        if action == 'generate_all':
            # Generate scripts for ALL animals in the database
            print("🚀 Starting batch generation for ALL animals...")
            animals = generator.get_all_animals()
            
            for animal in animals:
                script_text = generator.generate_script(animal)
                
                timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
                # Use animal name in key for easier identification
                script_key = f"scripts/animal_{animal}_{timestamp}.txt"
                job_id = f"job_{animal}_{timestamp}"
                
                # Upload to S3
                s3.put_object(Bucket=S3_BUCKET, Key=script_key, Body=script_text.encode('utf-8'))
                
                # Save to DynamoDB
                table = dynamodb.Table(DYNAMODB_TABLE)
                table.put_item(Item={
                    'JobId': job_id,
                    'CreatedAt': int(datetime.utcnow().timestamp()),
                    'ScriptKey': script_key,
                    'TemplateType': 'facts',
                    'Animal': animal,
                    'Status': 'ScriptGenerated'
                })
                
                # Invoke audio generator Lambda
                print(f"🎵 Triggering audio generation for {animal}...")
                lambda_client = boto3.client('lambda')
                audio_payload = {
                    'job_id': job_id,
                    'script_key': script_key
                }
                lambda_client.invoke(
                    FunctionName='instagram-reel-audio-generator',
                    InvocationType='Event',  # Async invocation
                    Payload=json.dumps(audio_payload)
                )
                
                results.append({'animal': animal, 'key': script_key})
                
            return {
                'statusCode': 200, 
                'body': json.dumps({
                    'message': f"Successfully generated {len(results)} scripts",
                    'scripts': results
                })
            }
            
        else:
            # Default: Generate single random script
            animals = generator.get_all_animals()
            animal = random.choice(animals)
            script_text = generator.generate_script(animal)
            
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            script_key = f"scripts/script_{timestamp}_facts.txt"
            job_id = f"job_{timestamp}"
            
            # Upload to S3
            s3.put_object(Bucket=S3_BUCKET, Key=script_key, Body=script_text.encode('utf-8'))
            
            # Save to DynamoDB
            table = dynamodb.Table(DYNAMODB_TABLE)
            table.put_item(Item={
                'JobId': job_id,
                'CreatedAt': int(datetime.utcnow().timestamp()),
                'ScriptKey': script_key,
                'TemplateType': 'facts',
                'Animal': animal,
                'Status': 'ScriptGenerated'
            })
            
            # Invoke audio generator Lambda
            print(f"🎵 Triggering audio generation for {animal}...")
            lambda_client = boto3.client('lambda')
            audio_payload = {
                'job_id': job_id,
                'script_key': script_key
            }
            lambda_client.invoke(
                FunctionName='instagram-reel-audio-generator',
                InvocationType='Event',  # Async invocation
                Payload=json.dumps(audio_payload)
            )
            
            return {'statusCode': 200, 'body': json.dumps({'job_id': job_id, 'script_key': script_key, 'animal': animal})}
    
    except Exception as e:
        print(f"Error: {str(e)}")
        return {'statusCode': 500, 'body': json.dumps({'error': str(e)})}
