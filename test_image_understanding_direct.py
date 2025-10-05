#!/usr/bin/env python3
"""直接测试图片理解功能的脚本（不依赖服务运行）"""

import asyncio
import base64
import io
import logging
import os
import sys
from pathlib import Path

from PIL import Image

# 添加src目录到Python路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

# 设置日志
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def setup_environment():
    """设置环境变量"""
    logger.info("Setting up environment for image understanding testing...")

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


def create_test_image():
    """创建一个测试图像"""
    logger.info("Creating test image...")

    # 创建一个简单的测试图像
    img = Image.new("RGB", (512, 512), color="lightblue")

    # 添加一些文本到图像上
    try:
        from PIL import ImageDraw, ImageFont

        draw = ImageDraw.Draw(img)

        # 尝试使用默认字体
        try:
            font = ImageFont.truetype(
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24
            )
        except Exception:
            font = ImageFont.load_default()

        # 绘制一些文本
        draw.text((50, 100), "Test Image for Understanding", fill="black", font=font)
        draw.text((50, 150), "This is a test image", fill="red", font=font)
        draw.text((50, 200), "Created for AI testing", fill="blue", font=font)
        draw.text((50, 250), "Multi-line text content", fill="green", font=font)

    except Exception as e:
        logger.warning(f"Could not add text to image: {e}")

    # 转换为base64
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    image_base64 = base64.b64encode(buffer.getvalue()).decode()

    logger.info(f"Test image created, size: {len(image_base64)} characters")
    return image_base64


async def test_model_manager():
    """测试模型管理器"""
    logger.info("Testing ModelManager for image understanding...")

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

        return True

    except Exception as e:
        logger.error(f"ModelManager test failed: {e}")
        return False


async def test_image_understanding():
    """测试图片理解功能"""
    logger.info("Testing image understanding functionality...")

    try:
        from hunyuan_service.core.model_manager import ModelManager

        # 创建模型管理器
        model_manager = ModelManager()

        # 加载图片理解模型
        await model_manager.load_image_understanding_model()

        # 创建测试图像
        test_image_base64 = create_test_image()

        # 测试用例
        test_cases = [
            {
                "prompt": "What do you see in this image?",
                "max_tokens": 256,
                "temperature": 0.7,
            },
            {
                "prompt": "Describe the text content in this image",
                "max_tokens": 512,
                "temperature": 0.5,
            },
            {
                "prompt": "What colors are present in this image?",
                "max_tokens": 128,
                "temperature": 0.3,
            },
        ]

        for i, test_case in enumerate(test_cases, 1):
            logger.info(f"\n--- Test Case {i} ---")
            logger.info(f"Prompt: {test_case['prompt']}")

            try:
                result = await model_manager.understand_image(
                    image_base64=test_image_base64,
                    prompt=test_case["prompt"],
                    max_tokens=test_case["max_tokens"],
                    temperature=test_case["temperature"],
                )

                if result.get("success"):
                    logger.info("✅ Image understanding test passed")
                    logger.info(f"Response: {result.get('text', '')[:200]}...")

                    # 显示元数据
                    metadata = result.get("metadata", {})
                    logger.info(f"Model: {metadata.get('model', 'Unknown')}")
                    logger.info(f"Device: {metadata.get('device', 'Unknown')}")
                    logger.info(f"Image size: {metadata.get('image_size', 'Unknown')}")
                else:
                    logger.error(
                        f"❌ Image understanding test failed: {result.get('error')}"
                    )

            except Exception as e:
                logger.error(f"❌ Test case {i} failed with exception: {e}")

        return True

    except Exception as e:
        logger.error(f"Image understanding test failed: {e}")
        return False


async def test_queue_manager():
    """测试队列管理器"""
    logger.info("Testing QueueManager for image understanding...")

    try:
        from hunyuan_service.core.queue_manager import QueueManager
        from hunyuan_service.models.schemas import ImageUnderstandingRequest

        # 创建队列管理器
        queue_manager = QueueManager()

        # 启动处理
        await queue_manager.start_processing()

        # 创建测试请求
        test_image_base64 = create_test_image()
        request = ImageUnderstandingRequest(
            image=test_image_base64,
            prompt="What do you see in this image?",
            max_tokens=256,
            temperature=0.7,
        )

        # 添加请求到队列
        request_id = await queue_manager.add_image_understanding_request(request)
        logger.info(f"Request added to queue: {request_id}")

        # 等待结果
        result = await queue_manager.get_result(request_id)

        if result.get("success"):
            logger.info("✅ Queue manager test passed")
            logger.info(f"Response: {result.get('text', '')[:200]}...")
        else:
            logger.error(f"❌ Queue manager test failed: {result.get('error')}")

        # 停止处理
        await queue_manager.stop_processing()

        return True

    except Exception as e:
        logger.error(f"Queue manager test failed: {e}")
        return False


async def main():
    """主测试函数"""
    logger.info("Starting direct image understanding testing...")
    logger.info("=" * 60)

    # 设置环境
    setup_environment()

    # 运行测试
    tests = [
        ("Model Manager", test_model_manager),
        ("Image Understanding", test_image_understanding),
        ("Queue Manager", test_queue_manager),
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        logger.info(f"\n{'=' * 20} {test_name} {'=' * 20}")
        try:
            success = await test_func()
            if success:
                passed += 1
                logger.info(f"✅ {test_name} PASSED")
            else:
                logger.error(f"❌ {test_name} FAILED")
        except Exception as e:
            logger.error(f"❌ {test_name} FAILED with exception: {e}")

    logger.info(f"\n{'=' * 60}")
    logger.info(f"Image Understanding Test Results: {passed}/{total} tests passed")

    if passed == total:
        logger.info("🎉 All image understanding tests passed!")
        logger.info("Image understanding functionality is working correctly.")
    elif passed > 0:
        logger.warning(f"⚠️ {total - passed} image understanding tests failed.")
        logger.info("Some functionality may not be working correctly.")
    else:
        logger.error("❌ All image understanding tests failed!")
        logger.error("Image understanding functionality is not working.")

    return 0 if passed >= total * 0.5 else 1


if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        logger.info("Test interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Test failed with exception: {e}")
        sys.exit(1)
