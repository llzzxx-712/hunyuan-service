#!/usr/bin/env python3
"""图片理解功能使用示例"""

import asyncio
import base64
import io
import logging
import os
import sys
from pathlib import Path

import requests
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
    os.environ["SERVICE_MODE"] = "image_understanding"
    os.environ["HF_HOME"] = str(Path("./models").absolute())
    os.environ["TRANSFORMERS_CACHE"] = str(Path("./models").absolute())
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    os.environ["OFFLINE_MODE"] = "false"
    os.environ["USE_PLACEHOLDER_MODELS"] = "false"
    os.environ["DISABLE_MODEL_DOWNLOAD"] = "true"


def create_sample_image():
    """创建一个示例图像"""
    logger.info("Creating sample image...")

    # 创建一个包含多种元素的测试图像
    img = Image.new("RGB", (800, 600), color="lightblue")

    try:
        from PIL import ImageDraw, ImageFont

        draw = ImageDraw.Draw(img)

        # 尝试使用默认字体
        try:
            font_large = ImageFont.truetype(
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24
            )
            font_medium = ImageFont.truetype(
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18
            )
            font_small = ImageFont.truetype(
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14
            )
        except Exception:
            font_large = ImageFont.load_default()
            font_medium = ImageFont.load_default()
            font_small = ImageFont.load_default()

        # 绘制标题
        draw.text(
            (50, 50), "AI Image Understanding Test", fill="black", font=font_large
        )

        # 绘制一些形状
        draw.rectangle([(100, 120), (200, 220)], fill="red", outline="black", width=2)
        draw.ellipse([(250, 120), (350, 220)], fill="green", outline="black", width=2)
        draw.polygon(
            [(400, 120), (450, 170), (400, 220), (350, 170)],
            fill="blue",
            outline="black",
            width=2,
        )

        # 添加文本描述
        draw.text((100, 240), "Red Rectangle", fill="black", font=font_medium)
        draw.text((250, 240), "Green Circle", fill="black", font=font_medium)
        draw.text((350, 240), "Blue Diamond", fill="black", font=font_medium)

        # 添加更多内容
        draw.text((50, 300), "This image contains:", fill="black", font=font_medium)
        draw.text(
            (50, 330),
            "• Geometric shapes (rectangle, circle, diamond)",
            fill="black",
            font=font_small,
        )
        draw.text(
            (50, 350),
            "• Different colors (red, green, blue)",
            fill="black",
            font=font_small,
        )
        draw.text(
            (50, 370), "• Text labels and descriptions", fill="black", font=font_small
        )
        draw.text((50, 390), "• A light blue background", fill="black", font=font_small)

        # 添加一些装饰性元素
        for i in range(5):
            x = 50 + i * 100
            y = 450
            draw.ellipse(
                [x, y, x + 20, y + 20], fill="yellow", outline="orange", width=1
            )

        draw.text((50, 480), "Decorative yellow circles", fill="black", font=font_small)

    except Exception as e:
        logger.warning(f"Could not add text to image: {e}")

    # 转换为base64
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    image_base64 = base64.b64encode(buffer.getvalue()).decode()

    logger.info(f"Sample image created, size: {len(image_base64)} characters")
    return image_base64


async def test_direct_usage():
    """直接使用图片理解功能"""
    logger.info("Testing direct image understanding usage...")

    try:
        from hunyuan_service.core.model_manager import ModelManager

        # 创建模型管理器
        model_manager = ModelManager()
        logger.info(f"ModelManager created, device: {model_manager.device}")

        # 加载图片理解模型
        await model_manager.load_image_understanding_model()

        # 创建示例图像
        image_base64 = create_sample_image()

        # 保存图像到文件（可选）
        image_data = base64.b64decode(image_base64)
        with open("sample_image.png", "wb") as f:
            f.write(image_data)
        logger.info("Sample image saved as: sample_image.png")

        # 测试不同的理解任务
        test_cases = [
            {"prompt": "What do you see in this image?", "description": "基础图像理解"},
            {
                "prompt": "Describe all the shapes and colors in this image.",
                "description": "形状和颜色分析",
            },
            {
                "prompt": "What text is written in this image?",
                "description": "文本内容识别",
            },
            {
                "prompt": "List all the elements in this image in detail.",
                "description": "详细元素列表",
            },
            {
                "prompt": "What is the overall theme or purpose of this image?",
                "description": "图像主题分析",
            },
        ]

        for i, test_case in enumerate(test_cases, 1):
            logger.info(f"\n{'=' * 50}")
            logger.info(f"测试 {i}: {test_case['description']}")
            logger.info(f"提示词: {test_case['prompt']}")
            logger.info(f"{'=' * 50}")

            try:
                result = await model_manager.understand_image(
                    image_base64=image_base64,
                    prompt=test_case["prompt"],
                    max_tokens=512,
                    temperature=0.7,
                )

                if result.get("success"):
                    logger.info("✅ 图片理解成功!")
                    logger.info(f"🤖 AI回复: {result.get('text', '')}")

                    # 显示元数据
                    metadata = result.get("metadata", {})
                    logger.info(f"📊 模型: {metadata.get('model', 'Unknown')}")
                    logger.info(f"📱 设备: {metadata.get('device', 'Unknown')}")
                    logger.info(f"📐 图像尺寸: {metadata.get('image_size', 'Unknown')}")
                else:
                    logger.error(f"❌ 图片理解失败: {result.get('error')}")

            except Exception as e:
                logger.error(f"❌ 测试 {i} 异常: {e}")

        return True

    except Exception as e:
        logger.error(f"Direct usage test failed: {e}")
        return False


def test_api_usage():
    """测试API使用方式"""
    logger.info("Testing API usage for image understanding...")

    base_url = "http://localhost:8000"

    # 检查服务是否运行
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code != 200:
            logger.error("服务未运行，请先启动服务")
            return False
    except Exception as e:
        logger.error(f"无法连接到服务: {e}")
        logger.info("请先启动服务: python start_image_understanding_service.py")
        return False

    # 创建示例图像
    image_base64 = create_sample_image()

    # 测试API调用
    test_cases = [
        "What do you see in this image?",
        "Describe the shapes and colors in this image.",
        "What text is written in this image?",
    ]

    for i, prompt in enumerate(test_cases, 1):
        logger.info(f"\n--- API测试 {i}: {prompt} ---")

        try:
            response = requests.post(
                f"{base_url}/understand",
                json={
                    "image": image_base64,
                    "prompt": prompt,
                    "max_tokens": 256,
                    "temperature": 0.7,
                },
                timeout=60,
            )

            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    logger.info("✅ API调用成功!")
                    logger.info(f"🤖 AI回复: {result.get('text', '')}")
                else:
                    logger.error(f"❌ API调用失败: {result.get('error')}")
            else:
                logger.error(f"❌ HTTP错误: {response.status_code}")
                logger.error(f"响应: {response.text}")

        except Exception as e:
            logger.error(f"❌ API测试 {i} 异常: {e}")

    return True


async def main():
    """主函数"""
    logger.info("🚀 图片理解功能使用示例")
    logger.info("=" * 60)

    # 设置环境
    setup_environment()

    # 选择使用方式
    logger.info("请选择使用方式:")
    logger.info("1. 直接使用（推荐）- 不依赖服务运行")
    logger.info("2. API使用 - 需要服务运行")

    # 默认使用直接方式
    logger.info("使用直接方式...")

    # 直接使用测试
    success = await test_direct_usage()

    if success:
        logger.info("\n🎉 图片理解功能使用成功!")
        logger.info("\n📚 使用说明:")
        logger.info("1. 直接使用: python use_image_understanding.py")
        logger.info("2. API使用: 先启动服务，然后使用HTTP API")
        logger.info("3. 服务启动: python start_image_understanding_service.py")
        logger.info("4. API文档: http://localhost:8000/docs")
    else:
        logger.error("\n❌ 图片理解功能使用失败")
        logger.info("请检查模型是否正确加载")

    return 0 if success else 1


if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        logger.info("使用示例被用户中断")
        sys.exit(0)
    except Exception as e:
        logger.error(f"使用示例失败: {e}")
        sys.exit(1)
