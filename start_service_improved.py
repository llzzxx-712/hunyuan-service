#!/usr/bin/env python3
"""改进的服务启动脚本"""

import asyncio
import logging
import os
import sys
from pathlib import Path

# 添加src目录到Python路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

# 设置日志
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def setup_environment():
    """设置环境变量"""
    logger.info("Setting up environment...")

    # 设置HuggingFace环境
    os.environ["HF_HOME"] = str(Path("./models").absolute())
    os.environ["TRANSFORMERS_CACHE"] = str(Path("./models").absolute())
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"

    # 设置服务模式（如果未设置）
    if "SERVICE_MODE" not in os.environ:
        os.environ["SERVICE_MODE"] = "text_to_image"

    # 设置其他配置
    os.environ["OFFLINE_MODE"] = "false"
    os.environ["USE_PLACEHOLDER_MODELS"] = "false"
    os.environ["DISABLE_MODEL_DOWNLOAD"] = "true"

    logger.info(f"Service mode: {os.environ['SERVICE_MODE']}")
    logger.info(f"HF_HOME: {os.environ['HF_HOME']}")
    logger.info(f"Cache directory: {Path('./models').absolute()}")


def check_models():
    """检查模型文件"""
    logger.info("Checking model files...")

    models_dir = Path("./models")

    # 检查Qwen模型
    qwen_path = models_dir / "models--Qwen--Qwen2.5-VL-3B-Instruct"
    if not qwen_path.exists():
        logger.error(f"Qwen model not found: {qwen_path}")
        return False

    # 检查HunyuanDiT模型
    hunyuan_path = (
        models_dir / "models--Tencent-Hunyuan--HunyuanDiT-v1.1-Diffusers-Distilled"
    )
    if not hunyuan_path.exists():
        logger.error(f"HunyuanDiT model not found: {hunyuan_path}")
        return False

    logger.info("Model files check passed")
    return True


async def test_model_loading():
    """测试模型加载"""
    logger.info("Testing model loading...")

    try:
        from hunyuan_service.config import settings
        from hunyuan_service.core.model_manager import ModelManager

        # 创建模型管理器
        model_manager = ModelManager()
        logger.info(f"ModelManager created, device: {model_manager.device}")

        # 根据服务模式加载模型
        if settings.service_mode == "text_to_image":
            logger.info("Loading text-to-image model...")
            await model_manager.load_text_to_image_model()
            logger.info("Text-to-image model loaded successfully")
        elif settings.service_mode == "image_understanding":
            logger.info("Loading image understanding model...")
            await model_manager.load_image_understanding_model()
            logger.info("Image understanding model loaded successfully")

        # 获取模型信息
        model_info = model_manager.get_model_info()
        logger.info(f"Model info: {model_info}")

        return True

    except Exception as e:
        logger.error(f"Model loading test failed: {e}")
        return False


async def start_service():
    """启动服务"""
    logger.info("Starting Hunyuan Service...")

    try:
        import uvicorn
        from hunyuan_service.app import app

        # 启动服务
        config = uvicorn.Config(app, host="0.0.0.0", port=8000, log_level="info")
        server = uvicorn.Server(config)
        await server.serve()

    except Exception as e:
        logger.error(f"Failed to start service: {e}")
        return False


async def main():
    """主函数"""
    logger.info("Starting Hunyuan Service with improved model loading...")
    logger.info("=" * 60)

    # 设置环境
    setup_environment()

    # 检查模型文件
    if not check_models():
        logger.error("Model files check failed. Please ensure models are downloaded.")
        return 1

    # 测试模型加载
    if not await test_model_loading():
        logger.error("Model loading test failed. Starting service anyway...")
        # 继续启动服务，可能会使用占位符模型

    # 启动服务
    logger.info("Starting FastAPI service...")
    await start_service()

    return 0


if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        logger.info("Service stopped by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Service failed: {e}")
        sys.exit(1)
