terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 4.16"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.5"
    }
  }
  required_version = ">= 1.2.0"
}

provider "aws" {
  region = "us-east-1"
}

# --- Random Suffix for Unique Bucket Names ---

resource "random_id" "bucket_suffix" {
  byte_length = 4
}

# --- S3 Bucket for Pipeline Assets ---

resource "aws_s3_bucket" "pipeline_bucket" {
  bucket        = "instagram-reel-pipeline-${random_id.bucket_suffix.hex}"
  force_destroy = true

  tags = {
    Name        = "Instagram Reel Pipeline"
    Environment = "Production"
  }
}

# Create folder structure by uploading empty objects
resource "aws_s3_object" "scripts_folder" {
  bucket = aws_s3_bucket.pipeline_bucket.id
  key    = "scripts/"
  content = ""
}

resource "aws_s3_object" "audio_files_folder" {
  bucket = aws_s3_bucket.pipeline_bucket.id
  key    = "audio_files/"
  content = ""
}

resource "aws_s3_object" "backgrounds_folder" {
  bucket = aws_s3_bucket.pipeline_bucket.id
  key    = "backgrounds/"
  content = ""
}

resource "aws_s3_object" "output_reels_folder" {
  bucket = aws_s3_bucket.pipeline_bucket.id
  key    = "output_reels/"
  content = ""
}

resource "aws_s3_object" "assets_music_folder" {
  bucket = aws_s3_bucket.pipeline_bucket.id
  key    = "assets/music/"
  content = ""
}

# --- DynamoDB Table for Job Tracking ---

resource "aws_dynamodb_table" "reel_jobs" {
  name           = "ReelGenerationJobs"
  billing_mode   = "PAY_PER_REQUEST"
  hash_key       = "JobId"

  attribute {
    name = "JobId"
    type = "S"
  }

  attribute {
    name = "CreatedAt"
    type = "N"
  }

  global_secondary_index {
    name            = "CreatedAtIndex"
    hash_key        = "CreatedAt"
    projection_type = "ALL"
  }

  tags = {
    Name        = "Reel Generation Jobs"
    Environment = "Production"
  }
}

# --- Secrets Manager for ElevenLabs API Key ---

resource "aws_secretsmanager_secret" "elevenlabs_api_key" {
  name        = "elevenlabs-api-key-${random_id.bucket_suffix.hex}"
  description = "ElevenLabs API key for TTS generation"
}

resource "aws_secretsmanager_secret_version" "elevenlabs_api_key_value" {
  secret_id     = aws_secretsmanager_secret.elevenlabs_api_key.id
  secret_string = jsonencode({
    api_key = "sk_915fa319653cc7cd8176292eb800ec27a936743ca1ff5241"
  })
}

# --- SNS Topic for Notifications ---

resource "aws_sns_topic" "reel_notifications" {
  name = "reel-generation-complete"

  tags = {
    Name        = "Reel Generation Notifications"
    Environment = "Production"
  }
}

resource "aws_sns_topic_subscription" "email_subscription" {
  topic_arn = aws_sns_topic.reel_notifications.arn
  protocol  = "email"
  endpoint  = "zfeininger@gmail.com"
}

# --- IAM Role for Lambda Functions ---

resource "aws_iam_role" "lambda_execution_role" {
  name = "reel-pipeline-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
      }
    ]
  })
}

# Lambda basic execution policy
resource "aws_iam_role_policy_attachment" "lambda_basic_execution" {
  role       = aws_iam_role.lambda_execution_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

# Custom policy for S3, DynamoDB, and Secrets Manager access
resource "aws_iam_role_policy" "lambda_pipeline_policy" {
  name = "reel-pipeline-lambda-policy"
  role = aws_iam_role.lambda_execution_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:ListBucket"
        ]
        Resource = [
          aws_s3_bucket.pipeline_bucket.arn,
          "${aws_s3_bucket.pipeline_bucket.arn}/*"
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "dynamodb:PutItem",
          "dynamodb:GetItem",
          "dynamodb:UpdateItem",
          "dynamodb:Query"
        ]
        Resource = [
          aws_dynamodb_table.reel_jobs.arn,
          "${aws_dynamodb_table.reel_jobs.arn}/index/*"
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "secretsmanager:GetSecretValue"
        ]
        Resource = aws_secretsmanager_secret.elevenlabs_api_key.arn
      },
      {
        Effect = "Allow"
        Action = [
          "polly:SynthesizeSpeech"
        ]
        Resource = "*"
      }
    ]
  })
}

# --- Outputs ---

output "s3_bucket_name" {
  description = "S3 bucket for pipeline assets"
  value       = aws_s3_bucket.pipeline_bucket.bucket
}

output "dynamodb_table_name" {
  description = "DynamoDB table for job tracking"
  value       = aws_dynamodb_table.reel_jobs.name
}

output "secrets_manager_arn" {
  description = "ARN of ElevenLabs API key secret"
  value       = aws_secretsmanager_secret.elevenlabs_api_key.arn
}

output "sns_topic_arn" {
  description = "SNS topic for notifications"
  value       = aws_sns_topic.reel_notifications.arn
}

output "lambda_role_arn" {
  description = "IAM role ARN for Lambda functions"
  value       = aws_iam_role.lambda_execution_role.arn
}
