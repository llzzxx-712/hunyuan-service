#!/bin/bash

set -e  # 遇到错误立即退出

echo "🚀 Setting up Hunyuan Service development environment..."

# 检查是否在项目根目录
if [ ! -f "pyproject.toml" ]; then
    echo "❌ Error: Please run this script from the project root directory"
    exit 1
fi

# 检查uv是否安装
if ! command -v uv &> /dev/null; then
    echo "📥 Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    source ~/.bashrc
fi

# 同步依赖
echo "📦 Installing dependencies..."
uv sync

# 安装pre-commit钩子
echo "🔧 Installing pre-commit hooks..."
uv run pre-commit install

# 创建必要的目录
echo "📁 Creating necessary directories..."
mkdir -p models
mkdir -p logs

# 设置环境变量
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found, creating from template..."
    cat > .env << 'ENV'
# 服务配置
SERVICE_MODE=text_to_image
HOST=0.0.0.0
PORT=8000

# 模型配置
MODEL_CACHE_DIR=./models
# HF_TOKEN=your_huggingface_token_here

# 开发环境配置
DEBUG=true
LOG_LEVEL=INFO
ENV
fi

# 验证安装
echo "✅ Verifying installation..."
uv run python -c "
import sys
sys.path.insert(0, 'src')
try:
    from hunyuan_service.config import settings
    from hunyuan_service import __version__
    print(f'✅ Configuration loaded: {settings.service_mode}')
    print(f'✅ Package version: {__version__}')
    print('🎉 All checks passed!')
except Exception as e:
    print(f'❌ Verification failed: {e}')
    sys.exit(1)
"

echo ""
echo "🎉 Development environment setup complete!"
echo ""
echo "Next steps:"
echo "1. Start the service: uv run python -m hunyuan_service"
echo "2. Run tests: uv run pytest"
echo "3. Format code: uv run ruff format ."
echo "4. Check code quality: uv run ruff check ."
