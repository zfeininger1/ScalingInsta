# AWS Instagram Reel Generation Pipeline v3
*Reflecting updates as of Dec 18, 2025*

## Visual Architecture Diagram (v3)

```mermaid
flowchart TD
    %% Trigger
    EventBridge([EventBridge Schedule<br/>Daily 11:05 AM EST]) -->|0. Auto-Trigger| ScriptGen
    
    %% Stage 1: Script
    ScriptGen[Script Generator Lambda<br/>OpenAI GPT-4o-mini]
    ScriptGen -->|1. Generate script| S3_Script[(S3: scripts/)]
    ScriptGen -->|2. Save metadata| DDB[(DynamoDB<br/>ReelGenerationJobs)]
    ScriptGen -->|3. Trigger async| AudioGen[Audio Generator Lambda<br/>AWS Polly]
    
    %% Stage 2: Audio (Updated)
    AudioGen -->|4. Read script| S3_Script
    AudioGen -->|5. Generate audio - Neural| S3_Audio[(S3: audio_files/)]
    AudioGen -->|6. Update status| DDB
    AudioGen -->|7. Trigger async| VideoGen[Video Assembler Lambda<br/>Docker + MoviePy]
    
    %% Stage 3: Video
    VideoGen -->|8. Read script & audio| S3_Script[S3: scripts/]
    VideoGen -->|9. Read background| S3_BG[(S3: backgrounds/)]
    VideoGen -->|10. Generate 2 Videos| S3_Video[(S3: output_reels/<br/>_minecraft.mp4<br/>_satisfying.mp4)]
    VideoGen -->|11. Trigger S3 Event| YouTubeUp[YouTube Uploader Lambda<br/>YouTube Data API v3]
    
    %% Stage 4: YouTube Upload (Updated)
    YouTubeUp -->|12. Read Refresh Token| Secrets[AWS Secrets Manager]
    YouTubeUp -->|13. Read Video| S3_Video
    YouTubeUp -->|14. Auth - OAuth 2.0| GoogleAuth[Google Auth Library]
    GoogleAuth -->|15. Upload| YouTube[YouTube Data API]
    YouTubeUp -->|16. Update Status| DDB
    
    %% External Services & Config
    Secrets -.->|OpenAI API Key| ScriptGen
    IAM[IAM Role] -.->|Polly Permissions| AudioGen
    Secrets -.->|YouTube Refresh Tokens| YouTubeUp
    
    %% Styling
    style EventBridge fill:#ffeb3b,stroke:#fbc02d
    style ScriptGen fill:#a8daff
    style AudioGen fill:#a8daff
    style VideoGen fill:#a8daff
    style YouTubeUp fill:#ff6b6b,color:white,stroke:#c0392b
    style GoogleAuth fill:#ffcccb,stroke:#e74c3c
    style YouTube fill:#f00,color:white
    style S3_Script fill:#ffe6cc
    style S3_Audio fill:#ffe6cc
    style S3_Video fill:#ffe6cc
    style S3_BG fill:#ffe6cc
    style DDB fill:#d4edda
    style Secrets fill:#f8d7da
    style IAM fill:#e2e2e2
```

## Update Log
- **Audio Generator**: Moved from ElevenLabs to **AWS Polly** (Neural Engine) for reliability and native AWS integration.
- **YouTube Uploader**: Moved from Selenium/Headless Chrome to **YouTube Data API v3** (OAuth 2.0) for stability and lower resource usage.
