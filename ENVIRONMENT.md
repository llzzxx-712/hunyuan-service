# 环境配置指南

## 🔧 环境变量配置

### 基础服务配置

```bash
# 服务模式
SERVICE_MODE=text_to_image  # 或 image_understanding

# 服务地址和端口
HOST=0.0.0.0
PORT=8000

# 调试模式
DEBUG=false
LOG_LEVEL=INFO
```

### 模型配置

```bash
# 模型缓存目录
MODEL_CACHE_DIR=./models

# HuggingFace 配置
HF_TOKEN=your_huggingface_token_here
HF_HOME=/path/to/huggingface/cache
TRANSFORMERS_CACHE=/path/to/transformers/cache
```

### 性能配置

```bash
# 队列配置
MAX_QUEUE_SIZE=100
REQUEST_TIMEOUT=300  # 5分钟
MODEL_TIMEOUT=600    # 10分钟

# 内存配置
MAX_MEMORY_USAGE=0.8  # 80%内存使用率
ENABLE_MODEL_OPTIMIZATION=true
```

### Docker 配置

```bash
# Docker 模式
DOCKER_MODE=true
VOLUME_MOUNT_PATH=/host/models
```

## 🐳 Docker 环境配置

### 1. 基础 Docker 运行

```bash
# 构建镜像
docker build -t hunyuan-service .

# 运行容器（文生图模式）
docker run -p 8000:8000 \
  -e SERVICE_MODE=text_to_image \
  -v $(pwd)/models:/home/app/models \
  hunyuan-service

# 运行容器（图片理解模式）
docker run -p 8000:8000 \
  -e SERVICE_MODE=image_understanding \
  -v $(pwd)/models:/home/app/models \
  hunyuan-service
```

### 2. 高级 Docker 配置

```bash
# 使用环境变量文件
docker run -p 8000:8000 \
  --env-file .env \
  -v $(pwd)/models:/home/app/models \
  hunyuan-service

# 设置 HuggingFace 缓存
docker run -p 8000:8000 \
  -e SERVICE_MODE=text_to_image \
  -e HF_HOME=/home/app/models \
  -e TRANSFORMERS_CACHE=/home/app/models \
  -v $(pwd)/models:/home/app/models \
  hunyuan-service
```

### 3. Docker Compose 配置

```yaml
version: '3.8'
services:
  hunyuan-service:
    build: .
    ports:
      - "8000:8000"
    environment:
      - SERVICE_MODE=text_to_image
      - HF_HOME=/app/models
      - TRANSFORMERS_CACHE=/app/models
    volumes:
      - ./models:/app/models
    restart: unless-stopped
```

## 🔍 环境验证

### 1. 配置验证脚本

```bash
# 运行配置验证
python scripts/validate_config.py
```

### 2. 手动验证步骤

```bash
# 检查环境变量
echo $SERVICE_MODE
echo $HF_HOME
echo $TRANSFORMERS_CACHE

# 检查目录权限
ls -la ./models
mkdir -p ./models/test
rm -rf ./models/test

# 检查 Python 依赖
python -c "import torch, transformers, fastapi; print('Dependencies OK')"
```

## 📊 性能优化配置

### 1. 内存优化

```bash
# 限制内存使用
export MAX_MEMORY_USAGE=0.7

# 启用模型优化
export ENABLE_MODEL_OPTIMIZATION=true
```

### 2. 缓存优化

```bash
# 设置专用缓存目录
export HF_HOME=/fast/ssd/huggingface
export TRANSFORMERS_CACHE=/fast/ssd/transformers

# 使用符号链接节省空间
ln -s /shared/models ./models
```

### 3. 网络优化

```bash
# 设置代理（如果需要）
export HTTP_PROXY=http://proxy:8080
export HTTPS_PROXY=http://proxy:8080

# 设置 HuggingFace 镜像
export HF_ENDPOINT=https://hf-mirror.com
```

## 🚀 生产环境配置

### 1. 系统服务配置

```bash
# 创建 systemd 服务文件
sudo tee /etc/systemd/system/hunyuan-service.service > /dev/null <<EOF
[Unit]
Description=Hunyuan AI Service
After=network.target

[Service]
Type=simple
User=app
WorkingDirectory=/opt/hunyuan-service
Environment=SERVICE_MODE=text_to_image
Environment=HF_HOME=/opt/hunyuan-service/models
Environment=TRANSFORMERS_CACHE=/opt/hunyuan-service/models
ExecStart=/opt/hunyuan-service/.venv/bin/python -m hunyuan_service
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# 启用服务
sudo systemctl enable hunyuan-service
sudo systemctl start hunyuan-service
```

### 2. Nginx 反向代理配置

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # WebSocket support
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

## 🔧 故障排除

### 1. 常见问题

**模型加载失败：**
```bash
# 检查网络连接
curl -I https://huggingface.co

# 检查 HuggingFace token
echo $HF_TOKEN

# 检查缓存目录权限
ls -la $HF_HOME
```

**内存不足：**
```bash
# 检查内存使用
free -h
ps aux --sort=-%mem | head

# 调整内存限制
export MAX_MEMORY_USAGE=0.6
```

**端口冲突：**
```bash
# 检查端口使用
netstat -tlnp | grep 8000
lsof -i :8000

# 更改端口
export PORT=8001
```

### 2. 日志调试

```bash
# 启用详细日志
export LOG_LEVEL=DEBUG
export DEBUG=true

# 查看服务日志
journalctl -u hunyuan-service -f

# 查看 Docker 日志
docker logs hunyuan-service -f
```

## 📝 环境变量参考

| 变量名 | 默认值 | 描述 |
|--------|--------|------|
| `SERVICE_MODE` | `text_to_image` | 服务模式 |
| `HOST` | `0.0.0.0` | 服务主机 |
| `PORT` | `8000` | 服务端口 |
| `MODEL_CACHE_DIR` | `/app/models` | 模型缓存目录 |
| `HF_TOKEN` | `None` | HuggingFace token |
| `HF_HOME` | `MODEL_CACHE_DIR` | HuggingFace 主目录 |
| `TRANSFORMERS_CACHE` | `MODEL_CACHE_DIR` | Transformers 缓存目录 |
| `MAX_QUEUE_SIZE` | `100` | 最大队列大小 |
| `REQUEST_TIMEOUT` | `300` | 请求超时时间（秒） |
| `MODEL_TIMEOUT` | `600` | 模型超时时间（秒） |
| `DEBUG` | `false` | 调试模式 |
| `LOG_LEVEL` | `INFO` | 日志级别 |
| `MAX_MEMORY_USAGE` | `0.8` | 最大内存使用率 |
| `ENABLE_MODEL_OPTIMIZATION` | `true` | 启用模型优化 |
| `DOCKER_MODE` | `false` | Docker 模式 |
| `VOLUME_MOUNT_PATH` | `None` | 卷挂载路径 |
