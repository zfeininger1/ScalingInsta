# Docker Deployment for Video Assembler Lambda

This document explains the Docker-based deployment process for the `instagram-reel-video-assembler` Lambda function, why it is necessary, and how it fits into the AWS architecture.

## Why Docker?

We chose to deploy this specific Lambda function as a Docker container image rather than a standard ZIP file for three main reasons:

1.  **Size Limitations**:
    *   **AWS Lambda ZIP Limit**: 50MB (zipped) / 250MB (unzipped).
    *   **Our Dependencies**: The `video_assembler` requires heavy libraries like `torch` (PyTorch), `ffmpeg`, and `ImageMagick`. These easily exceed the 250MB unzipped limit.
    *   **Docker Limit**: AWS Lambda supports container images up to **10GB**, providing ample space for these large dependencies.

2.  **System Dependencies**:
    *   The `moviepy` library relies on system-level tools like `ffmpeg` (for video processing) and `ImageMagick` (for text generation).
    *   These tools are not available in the standard AWS Lambda Python runtime environment.
    *   A Dockerfile allows us to install these system packages (`yum install ffmpeg ImageMagick`) directly into the environment where our code runs.

3.  **Compilation Requirements**:
    *   The `tiktoken` library (used by OpenAI models) requires a Rust compiler to build from source if pre-built wheels aren't available for the specific architecture.
    *   Our Dockerfile handles this complex build process (installing Rust, compiling) in a controlled environment, ensuring the final artifact works perfectly on AWS.

## How the Docker Process Works

The deployment utilizes a **Multi-Stage Docker Build** to optimize size and security:

1.  **Stage 1: Builder**:
    *   Starts with the base Python 3.10 Lambda image.
    *   Installs build tools: `gcc`, `rust`, `tar`, `gzip`.
    *   Compiles Python dependencies (like `tiktoken` and `torch`) and installs them to a temporary directory.
    *   *Note: This stage is heavy (contains compilers) and is discarded after the build.*

2.  **Stage 2: Final Runtime**:
    *   Starts fresh with a clean Python 3.10 Lambda image.
    *   Installs only the required runtime system libraries: `ffmpeg`, `ImageMagick`, `ghostscript`.
    *   **Copies** the compiled Python dependencies from the Builder stage.
    *   Copies our source code (`src/` and `lambda_function.py`).
    *   *Result: A lean, production-ready image without unnecessary build tools.*

3.  **Deployment (`deploy_lambdas.sh`)**:
    *   **Build**: Runs `docker build` with `--platform linux/amd64` (to match Lambda's architecture) and `--provenance=false` (to ensure AWS compatibility).
    *   **Tag**: Tags the image with the AWS ECR repository URI.
    *   **Push**: Uploads the image to Amazon Elastic Container Registry (ECR).
    *   **Update**: Tells the AWS Lambda service to pull the new image from ECR.

## AWS Architecture Plan

This Dockerized Lambda is a critical component of the Instagram Reel Pipeline:

1.  **Storage (ECR)**: The Docker image is stored in **Amazon ECR** (Elastic Container Registry). This is where Lambda pulls the code from.
2.  **Trigger**: The function is designed to be triggered by **Amazon S3** events (when audio files are uploaded) or **DynamoDB Streams**.
3.  **Execution**: When triggered, AWS Lambda spins up a container from our image.
4.  **Output**: The function processes the inputs (script, audio) using the installed tools (`ffmpeg`, `moviepy`) to generate a video file, which is then saved back to an **S3 Output Bucket**.

This setup ensures a scalable, serverless video production pipeline that can handle complex processing requirements without managing servers.
