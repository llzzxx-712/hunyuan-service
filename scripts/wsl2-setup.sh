#!/bin/bash

echo "🚀 Setting up WSL2 environment for Hunyuan Service..."

# 检查 Docker 是否安装
if ! command -v docker &> /dev/null; then
    echo "📦 Installing Docker..."
    # 更新包列表
    sudo apt-get update

    # 安装必要的包
    sudo apt-get install -y \
        apt-transport-https \
        ca-certificates \
        curl \
        gnupg \
        lsb-release

    # 添加 Docker 官方 GPG 密钥
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

    # 设置稳定版仓库
    echo \
        "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu \
        $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

    # 安装 Docker Engine
    sudo apt-get update
    sudo apt-get install -y docker-ce docker-ce-cli containerd.io

    # 启动 Docker 服务
    sudo systemctl start docker
    sudo systemctl enable docker

    # 将当前用户添加到 docker 组
    sudo usermod -aG docker $USER

    echo "✅ Docker installed successfully"
else
    echo "✅ Docker is already installed"
fi

# 检查 Docker 是否运行
if ! docker info > /dev/null 2>&1; then
    echo "🔄 Starting Docker service..."
    sudo systemctl start docker
fi

# 检查 Docker Compose
if ! command -v docker-compose &> /dev/null; then
    echo "📦 Installing Docker Compose..."
    sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
    echo "✅ Docker Compose installed successfully"
else
    echo "✅ Docker Compose is already installed"
fi

# 创建必要的目录
echo "📁 Creating necessary directories..."
mkdir -p models
mkdir -p logs

# 设置权限
chmod +x scripts/*.sh

echo "🎉 WSL2 environment setup completed!"
echo ""
echo "Next steps:"
echo "1. Log out and log back in to apply docker group changes"
echo "2. Run: ./scripts/wsl2-test.sh"
