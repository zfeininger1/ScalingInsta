#!/bin/bash

# Update and install dependencies
sudo apt-get update
sudo apt-get install -y python3-pip ffmpeg git

# Install Python dependencies
pip3 install moviepy elevenlabs openai-whisper gtts boto3

# Create project directory structure
mkdir -p /home/ubuntu/ScalingInsta
cd /home/ubuntu/ScalingInsta
mkdir -p src tools assets/music backgrounds scripts audio_files output_reels temp_audio

# Set permissions
chown -R ubuntu:ubuntu /home/ubuntu/ScalingInsta

echo "Setup complete! Clone your repo or copy files to /home/ubuntu/ScalingInsta"
