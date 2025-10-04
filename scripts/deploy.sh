#!/bin/bash

set -e

echo "🚀 Deploying Hunyuan Service..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Create models directory if it doesn't exist
mkdir -p models

# Set default environment variables
export HF_TOKEN=${HF_TOKEN:-""}
export SERVICE_MODE=${SERVICE_MODE:-"text_to_image"}

echo "📦 Building Docker image..."
docker build -t hunyuan-service:latest .

echo "🔄 Starting service in $SERVICE_MODE mode..."

if [ "$SERVICE_MODE" = "text_to_image" ]; then
    echo "🖼️ Starting text-to-image service on port 8000..."
    docker run -d \
        --name hunyuan-service \
        -p 8000:8000 \
        -e SERVICE_MODE=text_to_image \
        -e HF_HOME=/app/models \
        -e TRANSFORMERS_CACHE=/app/models \
        -e HF_TOKEN="$HF_TOKEN" \
        -v "$(pwd)/models:/app/models" \
        hunyuan-service:latest
elif [ "$SERVICE_MODE" = "image_understanding" ]; then
    echo "📝 Starting image understanding service on port 8000..."
    docker run -d \
        --name hunyuan-service \
        -p 8000:8000 \
        -e SERVICE_MODE=image_understanding \
        -e HF_HOME=/app/models \
        -e TRANSFORMERS_CACHE=/app/models \
        -e HF_TOKEN="$HF_TOKEN" \
        -v "$(pwd)/models:/app/models" \
        hunyuan-service:latest
else
    echo "❌ Invalid SERVICE_MODE. Use 'text_to_image' or 'image_understanding'"
    exit 1
fi

echo "⏳ Waiting for service to start..."
sleep 10

echo "🔍 Testing service health..."
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Service is healthy!"
    echo "🌐 Service is running at http://localhost:8000"
    echo "📚 API documentation at http://localhost:8000/docs"
else
    echo "❌ Service health check failed"
    echo "📋 Checking logs..."
    docker logs hunyuan-service
    exit 1
fi

echo "🎉 Deployment completed successfully!"
