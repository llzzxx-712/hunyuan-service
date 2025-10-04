#!/usr/bin/env python3
"""启动图片理解服务的专用脚本"""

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
    logger.info("Setting up environment for image understanding service...")

    # 设置服务模式为图片理解
    os.environ["SERVICE_MODE"] = "image_understanding"

    # 设置HuggingFace环境
    os.environ["HF_HOME"] = str(Path("./models").absolute())
    os.environ["TRANSFORMERS_CACHE"] = str(Path("./models").absolute())
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"

    # 设置其他配置
    os.environ["OFFLINE_MODE"] = "false"
    os.environ["USE_PLACEHOLDER_MODELS"] = "false"
    os.environ["DISABLE_MODEL_DOWNLOAD"] = "true"

    logger.info(f"Service mode: {os.environ['SERVICE_MODE']}")
    logger.info(f"HF_HOME: {os.environ['HF_HOME']}")
    logger.info(f"Cache directory: {Path('./models').absolute()}")


def check_models():
    """检查模型文件"""
    logger.info("Checking model files for image understanding...")

    models_dir = Path("./models")

    # 检查Qwen模型（图片理解）
    qwen_path = models_dir / "models--Qwen--Qwen2.5-VL-3B-Instruct"
    if not qwen_path.exists():
        logger.error(f"Qwen model not found: {qwen_path}")
        logger.info("请确保已下载Qwen2.5-VL-3B-Instruct模型")
        return False

    logger.info("✅ Qwen2.5-VL-3B模型文件检查通过")
    return True


async def test_model_loading():
    """测试模型加载"""
    logger.info("Testing Qwen2.5-VL model loading...")

    try:
        from hunyuan_service.core.model_manager import ModelManager

        # 创建模型管理器
        model_manager = ModelManager()
        logger.info(f"ModelManager created, device: {model_manager.device}")

        # 加载图片理解模型
        logger.info("Loading image understanding model...")
        await model_manager.load_image_understanding_model()

        if model_manager.image_understanding_model is None:
            logger.error("❌ Image understanding model is None after loading")
            return False

        # 获取模型信息
        model_info = model_manager.get_model_info()
        logger.info(f"Model info: {model_info}")

        # 测试图片理解功能
        logger.info("Testing image understanding functionality...")

        # 创建一个测试图像
        import base64
        import io

        from PIL import Image

        # 创建简单的测试图像
        test_img = Image.new("RGB", (256, 256), color="lightblue")
        buffer = io.BytesIO()
        test_img.save(buffer, format="PNG")
        test_image_base64 = base64.b64encode(buffer.getvalue()).decode()

        # 测试图片理解
        result = await model_manager.understand_image(
            image_base64=test_image_base64,
            prompt="What do you see in this image?",
            max_tokens=128,
            temperature=0.7,
        )

        if result.get("success"):
            logger.info("✅ Image understanding test passed")
            logger.info(f"Response: {result.get('text', '')[:100]}...")
            return True
        else:
            logger.error(f"❌ Image understanding test failed: {result.get('error')}")
            return False

    except Exception as e:
        logger.error(f"Model loading test failed: {e}")
        return False


async def start_service():
    """启动服务"""
    logger.info("Starting Hunyuan Service in image understanding mode...")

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
    logger.info("Starting Hunyuan Service for Image Understanding...")
    logger.info("=" * 60)

    # 设置环境
    setup_environment()

    # 检查模型文件
    if not check_models():
        logger.error(
            "Model files check failed. Please ensure Qwen2.5-VL model is downloaded."
        )
        return 1

    # 测试模型加载
    if not await test_model_loading():
        logger.error("Model loading test failed. Starting service anyway...")
        # 继续启动服务，可能会使用占位符模型

    # 启动服务
    logger.info("Starting FastAPI service for image understanding...")
    logger.info("Service will be available at: http://localhost:8000")
    logger.info("API documentation: http://localhost:8000/docs")
    logger.info("Test with: python test_image_understanding.py")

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
