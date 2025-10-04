# 部署指南

## GitHub 仓库设置

### 1. 创建 GitHub 仓库

```bash
# 初始化 Git 仓库
git init
git add .
git commit -m "Initial commit: Hunyuan AI Service"

# 添加远程仓库
git remote add origin https://github.com/yourusername/hunyuan-service.git
git branch -M main
git push -u origin main
```

### 2. 配置 GitHub Actions

仓库已包含 `.github/workflows/ci.yml` 文件，支持：
- 自动测试
- 代码质量检查
- Docker 镜像构建
- 安全扫描

## Docker 部署

### 1. 本地开发部署

```bash
# 克隆仓库
git clone https://github.com/yourusername/hunyuan-service.git
cd hunyuan-service

# 设置环境变量
export HF_TOKEN=your_huggingface_token_here
export SERVICE_MODE=text_to_image

# 使用部署脚本
./scripts/deploy.sh
```

### 2. 手动 Docker 部署

```bash
# 构建镜像
docker build -t hunyuan-service .

# 文生图模式
docker run -d \
  --name hunyuan-text-to-image \
  -p 8000:8000 \
  -e SERVICE_MODE=text_to_image \
  -e HF_TOKEN=your_token \
  -v $(pwd)/models:/app/models \
  hunyuan-service

# 图片理解模式
docker run -d \
  --name hunyuan-image-understanding \
  -p 8001:8000 \
  -e SERVICE_MODE=image_understanding \
  -e HF_TOKEN=your_token \
  -v $(pwd)/models:/app/models \
  hunyuan-service
```

### 3. Docker Compose 部署

```bash
# 启动文生图服务
SERVICE_MODE=text_to_image docker-compose up hunyuan-text-to-image -d

# 启动图片理解服务
SERVICE_MODE=image_understanding docker-compose up hunyuan-image-understanding -d

# 同时启动两个服务
docker-compose up -d
```

## 测试部署

### 1. 健康检查

```bash
# 检查服务状态
curl http://localhost:8000/health

# 检查服务信息
curl http://localhost:8000/info

# 检查模型信息
curl http://localhost:8000/models/info
```

### 2. 功能测试

```bash
# 运行测试套件
python test_service.py
python test_model_integration.py
python test_websocket_client.py

# 运行单元测试
uv run pytest tests/ -v
```

### 3. API 测试

```bash
# 测试文生图（如果服务在 text_to_image 模式）
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "A beautiful sunset over mountains",
    "width": 512,
    "height": 512
  }'

# 测试图片理解（如果服务在 image_understanding 模式）
curl -X POST "http://localhost:8000/understand" \
  -H "Content-Type: application/json" \
  -d '{
    "image": "base64_encoded_image_data",
    "prompt": "What do you see in this image?"
  }'
```

## 🔧 环境配置

### 1. 环境变量

```bash
# 必需的环境变量
export HF_TOKEN=your_huggingface_token_here
export SERVICE_MODE=text_to_image  # 或 image_understanding

# 可选的环境变量
export HF_HOME=/path/to/huggingface/cache
export TRANSFORMERS_CACHE=/path/to/transformers/cache
export DEBUG=false
export LOG_LEVEL=INFO
```

### 2. 模型缓存

```bash
# 创建模型缓存目录
mkdir -p models

# 设置 HuggingFace 缓存
export HF_HOME=$(pwd)/models
export TRANSFORMERS_CACHE=$(pwd)/models
```

## 📊 监控和日志

### 1. 查看日志

```bash
# Docker 日志
docker logs hunyuan-service -f

# 系统日志
journalctl -u hunyuan-service -f
```

### 2. 性能监控

```bash
# 检查资源使用
docker stats hunyuan-service

# 检查队列状态
curl http://localhost:8000/queue/size
curl http://localhost:8000/queue/pending
```

## 故障排除

### 1. 常见问题

**模型加载失败：**
```bash
# 检查网络连接
curl -I https://huggingface.co

# 检查 HuggingFace token
echo $HF_TOKEN

# 检查缓存目录
ls -la models/
```

**内存不足：**
```bash
# 检查内存使用
free -h
docker stats

# 调整内存限制
docker run --memory=8g hunyuan-service
```

**端口冲突：**
```bash
# 检查端口使用
netstat -tlnp | grep 8000
lsof -i :8000

# 使用不同端口
docker run -p 8001:8000 hunyuan-service
```

### 2. 调试模式

```bash
# 启用调试日志
docker run -e DEBUG=true -e LOG_LEVEL=DEBUG hunyuan-service

# 进入容器调试
docker exec -it hunyuan-service bash
```

## 更新和维护

### 1. 更新服务

```bash
# 拉取最新代码
git pull origin main

# 重新构建镜像
docker build -t hunyuan-service:latest .

# 重启服务
docker stop hunyuan-service
docker rm hunyuan-service
./scripts/deploy.sh
```

### 2. 备份和恢复

```bash
# 备份模型缓存
tar -czf models-backup.tar.gz models/

# 恢复模型缓存
tar -xzf models-backup.tar.gz
```

## 生产环境建议

### 1. 资源要求

- **CPU**: 4+ 核心
- **内存**: 16GB+ RAM
- **存储**: 50GB+ 可用空间
- **GPU**: 可选，用于加速推理

### 2. 安全配置

```bash
# 使用非 root 用户
docker run --user 1000:1000 hunyuan-service

# 限制资源使用
docker run --memory=8g --cpus=4 hunyuan-service

# 使用 secrets 管理敏感信息
docker run --secret source=hf_token,target=/run/secrets/hf_token hunyuan-service
```

### 3. 负载均衡

```nginx
upstream hunyuan_backend {
    server localhost:8000;
    server localhost:8001;
}

server {
    listen 80;
    location / {
        proxy_pass http://hunyuan_backend;
    }
}
```
