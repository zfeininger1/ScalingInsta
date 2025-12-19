#!/bin/bash
set -e

# Load config
source outputs.env

echo "🚀 Manual Deploy: Audio Generator (AWS Polly)"

cd lambda/audio_generator

echo "📦 No dependencies needed for Polly (boto3 is built-in)"
# Clean old package junk
rm -rf package
rm -f function.zip

echo "zip...ing"
# Just zip the python file
zip function.zip lambda_function.py > /dev/null

echo "☁️ Uploading to AWS..."
aws lambda update-function-code --function-name instagram-reel-audio-generator --zip-file fileb://function.zip > /dev/null

echo "✅ Done! 'instagram-reel-audio-generator' is now using AWS Polly."
rm function.zip
