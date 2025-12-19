#!/bin/bash
aws lambda invoke \
  --function-name instagram-reel-audio-generator \
  --region us-east-1 \
  --payload file://test_events/audio_event.json \
  --cli-binary-format raw-in-base64-out \
  --log-type Tail \
  --query 'LogResult' \
  --output text \
  audio_response.json | base64 --decode

echo ""
echo "Response:"
cat audio_response.json
