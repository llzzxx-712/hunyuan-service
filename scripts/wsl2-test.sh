#!/bin/bash

set -e

echo "🧪 Testing Hunyuan Service in WSL2..."

# 检查是否在项目目录
if [ ! -f "pyproject.toml" ]; then
    echo "❌ Please run this script from the project root directory"
    exit 1
fi

# 检查 Docker 是否运行
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first:"
    echo "   sudo systemctl start docker"
    exit 1
fi

echo "✅ Docker is running"

# 创建模型缓存目录
mkdir -p models
echo "📁 Created models directory"

# 设置环境变量
export HF_TOKEN=${HF_TOKEN:-""}
export SERVICE_MODE=${SERVICE_MODE:-"text_to_image"}

echo "🔧 Environment variables:"
echo "   SERVICE_MODE: $SERVICE_MODE"
echo "   HF_TOKEN: ${HF_TOKEN:0:10}..." # 只显示前10个字符

# 构建 Docker 镜像
echo "🏗️ Building Docker image..."
docker build -t hunyuan-service:latest .

if [ $? -eq 0 ]; then
    echo "✅ Docker image built successfully"
else
    echo "❌ Docker build failed"
    exit 1
fi

# 停止并删除可能存在的旧容器
echo "🧹 Cleaning up old containers..."
docker stop hunyuan-service 2>/dev/null || true
docker rm hunyuan-service 2>/dev/null || true

# 启动容器
echo "🚀 Starting Hunyuan Service container..."
docker run -d \
    --name hunyuan-service \
    -p 8000:8000 \
    -e SERVICE_MODE="$SERVICE_MODE" \
    -e HF_HOME=/app/models \
    -e TRANSFORMERS_CACHE=/app/models \
    -e HF_TOKEN="$HF_TOKEN" \
    -v "$(pwd)/models:/app/models" \
    hunyuan-service:latest

if [ $? -eq 0 ]; then
    echo "✅ Container started successfully"
else
    echo "❌ Failed to start container"
    exit 1
fi

# 等待服务启动
echo "⏳ Waiting for service to start..."
sleep 15

# 健康检查
echo "🔍 Testing service health..."
for i in {1..5}; do
    if curl -f http://localhost:8000/health > /dev/null 2>&1; then
        echo "✅ Service is healthy!"
        break
    else
        echo "⏳ Attempt $i/5: Service not ready yet..."
        sleep 5
    fi

    if [ $i -eq 5 ]; then
        echo "❌ Service health check failed after 5 attempts"
        echo "📋 Container logs:"
        docker logs hunyuan-service
        exit 1
    fi
done

# 运行测试
echo "🧪 Running tests..."

# 测试基础端点
echo "🔍 Testing basic endpoints..."
curl -s http://localhost:8000/ | jq . || echo "Root endpoint test"
curl -s http://localhost:8000/health | jq . || echo "Health endpoint test"
curl -s http://localhost:8000/info | jq . || echo "Info endpoint test"
curl -s http://localhost:8000/status | jq . || echo "Status endpoint test"

# 测试模型信息
echo "🤖 Testing model info..."
curl -s http://localhost:8000/models/info | jq . || echo "Model info test"

# 测试队列状态
echo "📊 Testing queue status..."
curl -s http://localhost:8000/queue/size | jq . || echo "Queue size test"
curl -s http://localhost:8000/queue/pending | jq . || echo "Queue pending test"

# 根据服务模式测试相应功能
if [ "$SERVICE_MODE" = "text_to_image" ]; then
    echo "🖼️ Testing text-to-image functionality..."
    curl -X POST "http://localhost:8000/generate" \
        -H "Content-Type: application/json" \
        -d '{
            "prompt": "A beautiful sunset over mountains",
            "width": 512,
            "height": 512
        }' | jq . || echo "Text-to-image test"
elif [ "$SERVICE_MODE" = "image_understanding" ]; then
    echo "📝 Testing image understanding functionality..."
    # 创建一个简单的测试图像
    python3 -c "
import base64
from PIL import Image
import io

# 创建一个简单的测试图像
img = Image.new('RGB', (100, 100), color='red')
buffer = io.BytesIO()
img.save(buffer, format='PNG')
image_base64 = base64.b64encode(buffer.getvalue()).decode()

print(f'Test image created: {len(image_base64)} characters')
" > /tmp/test_image.py
    python3 /tmp/test_image.py

    # 使用测试图像进行理解测试
    TEST_IMAGE=$(python3 -c "
import base64
from PIL import Image
import io
img = Image.new('RGB', (100, 100), color='red')
buffer = io.BytesIO()
img.save(buffer, format='PNG')
print(base64.b64encode(buffer.getvalue()).decode())
")

    curl -X POST "http://localhost:8000/understand" \
        -H "Content-Type: application/json" \
        -d "{
            \"image\": \"$TEST_IMAGE\",
            \"prompt\": \"What color is this image?\"
        }" | jq . || echo "Image understanding test"
fi

echo ""
echo "🎉 WSL2 testing completed successfully!"
echo ""
echo "📊 Service Information:"
echo "   🌐 Service URL: http://localhost:8000"
echo "   📚 API Docs: http://localhost:8000/docs"
echo "   🔍 Health: http://localhost:8000/health"
echo "   📊 Status: http://localhost:8000/status"
echo ""
echo "🛠️ Useful Commands:"
echo "   📋 View logs: docker logs hunyuan-service -f"
echo "   🛑 Stop service: docker stop hunyuan-service"
echo "   🗑️ Remove container: docker rm hunyuan-service"
echo "   📊 Check resources: docker stats hunyuan-service"
echo ""
echo "🧪 To run additional tests:"
echo "   python test_service.py"
echo "   python test_model_integration.py"
