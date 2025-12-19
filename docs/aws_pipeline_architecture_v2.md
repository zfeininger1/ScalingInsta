# AWS Instagram Reel Generation Pipeline v2

## Visual Architecture Diagram (v2)

![AWS Pipeline Architecture v2](aws_pipeline_diagramv2.png)

**Automated End-to-End Pipeline Flow**

```mermaid
flowchart TD
    %% Trigger
    EventBridge([EventBridge Schedule<br/>Daily 11:05 AM EST]) -->|0. Auto-Trigger| ScriptGen
    
    %% Stage 1: Script
    ScriptGen[Script Generator Lambda<br/>OpenAI GPT-4o-mini]
    ScriptGen -->|1. Generate script| S3_Script[(S3: scripts/)]
    ScriptGen -->|2. Save metadata| DDB[(DynamoDB<br/>ReelGenerationJobs)]
    ScriptGen -->|3. Trigger async| AudioGen[Audio Generator Lambda<br/>ElevenLabs TTS]
    
    %% Stage 2: Audio
    AudioGen -->|4. Read script| S3_Script
    AudioGen -->|5. Generate audio| S3_Audio[(S3: audio_files/)]
    AudioGen -->|6. Update status| DDB
    AudioGen -->|7. Trigger async| VideoGen[Video Assembler Lambda<br/>Docker + MoviePy]
    
    %% Stage 3: Video
    VideoGen -->|8. Read script & audio| S3_Script[S3: scripts/]
    VideoGen -->|9. Read background| S3_BG[(S3: backgrounds/)]
    VideoGen -->|10. Generate 2 Videos| S3_Video[(S3: output_reels/<br/>_minecraft.mp4<br/>_satisfying.mp4)]
    VideoGen -->|11. Trigger async| YouTubeUp[YouTube Uploader Lambda<br/>Docker + Selenium]
    
    %% Stage 4: YouTube Upload (New)
    YouTubeUp -->|12. Read Cookies| Secrets[AWS Secrets Manager]
    YouTubeUp -->|13. Read Video| S3_Video
    YouTubeUp -->|14. Launch Headless Chrome| Chrome["Chrome Browser<br/>(Inside Lambda)"]
    Chrome -->|15. Upload| YouTube[YouTube Studio]
    YouTubeUp -->|16. Update Status| DDB
    
    %% External Services & Config
    Secrets -.->|OpenAI API Key| ScriptGen
    Secrets -.->|ElevenLabs API Key| AudioGen
    Secrets -.->|YTCookies| YouTubeUp
    
    %% Styling
    style EventBridge fill:#ffeb3b,stroke:#fbc02d
    style ScriptGen fill:#a8daff
    style AudioGen fill:#a8daff
    style VideoGen fill:#a8daff
    style YouTubeUp fill:#ff6b6b,color:white,stroke:#c0392b
    style Chrome fill:#ffcccb,stroke:#e74c3c
    style YouTube fill:#f00,color:white
    style S3_Script fill:#ffe6cc
    style S3_Audio fill:#ffe6cc
    style S3_Video fill:#ffe6cc
    style S3_BG fill:#ffe6cc
    style DDB fill:#d4edda
    style Secrets fill:#f8d7da
```

## Pipeline Flow (v2)

### 🎯 Trigger Point
**Automated Daily Execution**: EventBridge Rule triggers at **11:05 AM EST** daily.

### ⚡ Execution Flow (6-8 minutes total)

1.  **Script Generation** (~30s)
    *   Generates factual script -> S3
    *   Triggers Audio Generator
2.  **Audio Generation** (~10s)
    *   Generates voiceover -> S3
    *   Triggers Video Assembler
3.  **Video Assembly** (~5 min)
    *   Creates **two** videos:
        *   `..._minecraft.mp4`
        *   `..._satisfying.mp4`
    *   Uploads both to S3
    *   **Triggers YouTube Uploader (x2)**
4.  **YouTube Upload** (~2 min) -- *NEW*
    *   **Minecraft Video** -> Uploads to Channel 1 (using `youtube-channel-1-cookies`)
    *   **Satisfying Video** -> Uploads to Channel 2 (using `youtube-channel-2-cookies`)
    *   Uses Headless Chrome + Selenium to automate the upload.

### AWS Resources (New)

| Function | Runtime | Type | Key Role |
| :--- | :--- | :--- | :--- |
| `instagram-reel-youtube-uploader` | Python 3.10 | Docker Image | Automates YouTube Studio upload using Selenium & Cookies |

### Secrets Configuration
| Secret Name | Purpose |
| :--- | :--- |
| `youtube-channel-1-cookies` | Browser cookies for Minecraft Channel |
| `youtube-channel-2-cookies` | Browser cookies for Satisfying Channel |
