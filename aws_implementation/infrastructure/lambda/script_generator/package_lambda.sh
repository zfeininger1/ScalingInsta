#!/bin/bash

# Configuration
LAMBDA_DIR="$(dirname "$0")"
PROJECT_ROOT="$LAMBDA_DIR/../../.."
BUILD_DIR="$LAMBDA_DIR/build"
ZIP_FILE="$LAMBDA_DIR/lambda_function.zip"

echo "🚀 Starting Lambda packaging..."

# Clean previous build
rm -rf "$BUILD_DIR"
rm -f "$ZIP_FILE"
mkdir -p "$BUILD_DIR"

# 1. Install dependencies
echo "📦 Installing dependencies..."
pip install -r "$LAMBDA_DIR/requirements.txt" -t "$BUILD_DIR" --quiet

# 2. Copy Lambda function code
echo "COPY Copying lambda_function.py..."
cp "$LAMBDA_DIR/lambda_function.py" "$BUILD_DIR/"

# 3. Copy shared script_factory module
echo "COPY Copying script_factory.py..."
cp "$PROJECT_ROOT/src/script_factory.py" "$BUILD_DIR/"

# 4. Create ZIP package
echo "🤐 Zipping package..."
cd "$BUILD_DIR"
zip -r9 "../lambda_function.zip" . -x "*.pyc" -x "__pycache__/*" --quiet
cd ..

# Cleanup
rm -rf "$BUILD_DIR"

echo "✅ Package created at: $ZIP_FILE"
echo "👉 Upload this zip file to your AWS Lambda function."
