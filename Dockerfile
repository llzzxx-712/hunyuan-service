# 使用多阶段构建减少镜像大小
FROM python:3.10-slim as builder

# 安装构建依赖
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# 安装 uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

# 设置工作目录
WORKDIR /app

# 复制项目文件
COPY pyproject.toml uv.lock ./

# 创建虚拟环境并安装依赖
RUN uv sync --no-dev

# 运行时阶段
FROM python:3.10-slim

# 安装运行时依赖
RUN apt-get update && apt-get install -y \
    libgomp1 \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender1 \
    libgthread-2.0-0 \
    libfontconfig1 \
    libxss1 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 创建非root用户
RUN useradd --create-home --shell /bin/bash app
USER app
WORKDIR /home/app

# 从构建阶段复制虚拟环境
COPY --from=builder /app/.venv /home/app/.venv

# 复制源代码
COPY --chown=app:app src/ ./src/

# 设置环境变量
ENV PATH="/home/app/.venv/bin:$PATH"
ENV PYTHONPATH="/home/app/src"
ENV MODEL_CACHE_DIR="/home/app/models"
ENV CACHE_DIR="/home/app/models"
ENV HF_HOME="/home/app/models"
ENV TRANSFORMERS_CACHE="/home/app/models"

# 创建模型缓存目录
RUN mkdir -p ${MODEL_CACHE_DIR}

# 暴露端口
EXPOSE 8000

# 健康检查
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# 启动命令
CMD ["python", "-m", "hunyuan_service"]
