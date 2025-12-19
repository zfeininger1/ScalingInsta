# Full Pipeline Process: ScalingInsta
*Last Updated: 2025-12-18*

## Overview
ScalingInsta is a fully automated, event-driven serverless pipeline designed to generate and upload "viral-style" short-form videos (Reels/Shorts) to YouTube. The entire process runs on AWS and is triggered automatically every day.

---

## 🔄 End-to-End Workflow

### 1. Daily Trigger (11:05 AM EST)
- **Service**: AWS EventBridge
- **Action**: A scheduled Cron Rule fires daily at 11:05 AM EST.
- **Payload**: It sends a JSON payload (e.g., `{"topic": "Minecraft Facts"}`) to the **Script Generator Lambda**.

### 2. Script Generation
- **Service**: AWS Lambda (Python 3.10)
- **AI Model**: OpenAI GPT-4o-mini
- **Process**:
  1.  Receives the topic.
  2.  Prompts GPT-4o-mini to generate a unique, engaging "Fact" script.
  3.  Formats the output into a "Hook" and "Body" text structure suitable for video overlays.
  4.  Uploads the text file (`script.txt`) to the **S3 Bucket**.
- **Output**: Saves `script.txt` to S3 and triggers the next step.

### 3. Audio Generation (AWS Polly)
- **Service**: AWS Lambda (Python 3.10)
- **Engine**: **AWS Polly (Neural Engine)**
- **Voice**: `Matthew` (Male, Neural)
- **Process**:
  1.  Triggered by the Script Generator.
  2.  Downloads the `script.txt` from S3.
  3.  Sends the text to AWS Polly's `SynthesizeSpeech` API.
  4.  Receives a high-fidelity MP3 audio stream.
  5.  Uploads the audio file (`audio.mp3`) to the **S3 Bucket**.
- **Why Polly?**: It offers unlimited free tier usage (5M chars/month), high reliability (AWS native), and consistent neurological voice quality, resolving previous issues with external API quotas and IP blocks.

### 4. Video Assembly
- **Service**: AWS Lambda (Container Image)
- **Tools**: Python 3.10, FFMPEG, MoviePy
- **Process**:
  1.  Triggered asynchronously after audio generation.
  2.  **Downloads Assets**:
      - The generated `audio.mp3`.
      - A random background gameplay video (e.g., *Minecraft* or *Satisfying Slime*) from S3.
      - Background music track.
  3.  **Assembly**:
      - clips the background video to the exact duration of the voiceover.
      - Overlays the "Hook" text for the first 3 seconds.
      - Overlays the "Body" text for the remainder.
      - Mixes the voiceover (100% volume) with background music (10% volume).
  4.  **Rendering**:
      - Renders **Two** distinct video files: one with Minecraft background, one with Satisfying background.
  5.  **Output**: Uploads both final video files (`.mp4`) to the **S3 Bucket**.

### 5. YouTube Upload (YouTube Data API)
- **Service**: AWS Lambda (Python 3.10)
- **Integration**: **YouTube Data API v3**
- **Process**:
  1.  Triggered by the upload of a new video file to S3.
  2.  **Authentication**:
      - Retrieves OAuth 2.0 credentials (`client_id`, `client_secret`, `refresh_token`) securely from **AWS Secrets Manager**.
      - Automatically refreshes the access token using the Google Auth library.
  3.  **Upload**:
      - Reads the video file from S3.
      - Metadata: Generates a title, description, and tags based on the script topic.
      - Uploads the video to the specific YouTube channel associated with the background type (Channel 1 for Minecraft, Channel 2 for Satisfying).
  4.  **Status**: Marks the job as complete in DynamoDB.

---

## 🏗️ Infrastructure Resources

| Resource | Name | Purpose |
| :--- | :--- | :--- |
| **S3 Bucket** | `instagram-reel-pipeline-[id]` | Stores scripts, audio, backgrounds, and final videos. |
| **DynamoDB** | `ReelGenerationJobs` | Tracks the state (ScriptGenerated, AudioGenerated, Uploaded) of every job. |
| **Secrets Manager** | `youtube-oauth-credentials-*` | Stores sensitive OAuth Refresh Tokens for YouTube channels. |
| **IAM Roles** | `reel-pipeline-lambda-role` | Grants permissions for Lambdas to access S3, Polly, and Secrets. |
