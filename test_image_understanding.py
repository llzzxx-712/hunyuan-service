#!/usr/bin/env python3
"""测试图片理解功能的完整脚本"""

import base64
import io
import os
import time

import requests
from PIL import Image


def create_test_image():
    """创建一个测试图像"""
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

    except Exception as e:
        print(f"Warning: Could not add text to image: {e}")

    # 转换为base64
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    image_base64 = base64.b64encode(buffer.getvalue()).decode()

    return image_base64


def test_image_understanding_api():
    """测试图片理解HTTP API"""
    base_url = "http://localhost:8000"

    print("👁️ 开始测试图片理解功能...")

    # 1. 检查服务状态
    print("\n1. 检查服务状态...")
    try:
        response = requests.get(f"{base_url}/status", timeout=5)
        if response.status_code == 200:
            status_data = response.json()
            print(f"✅ 服务状态: {status_data['status']}")
            print(f"   服务模式: {status_data['mode']}")
            print(f"   队列大小: {status_data['queue_size']}")

            # 检查是否是图片理解模式
            if status_data["mode"] != "image_understanding":
                print(
                    f"⚠️ 服务当前模式是 {status_data['mode']}，需要切换到 image_understanding 模式"
                )
                print("请设置环境变量: export SERVICE_MODE=image_understanding")
                return False
        else:
            print(f"❌ 服务状态检查失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 服务连接失败: {e}")
        return False

    # 2. 创建测试图像
    print("\n2. 创建测试图像...")
    test_image_base64 = create_test_image()
    print(f"✅ 测试图像创建完成，大小: {len(test_image_base64)} 字符")

    # 3. 测试图片理解API
    print("\n3. 测试图片理解API...")

    # 准备测试数据
    test_cases = [
        {
            "image": test_image_base64,
            "prompt": "What do you see in this image?",
            "max_tokens": 256,
            "temperature": 0.7,
        },
        {
            "image": test_image_base64,
            "prompt": "Describe the text content in this image",
            "max_tokens": 512,
            "temperature": 0.5,
        },
        {
            "image": test_image_base64,
            "prompt": "What colors are present in this image?",
            "max_tokens": 128,
            "temperature": 0.3,
        },
    ]

    for i, test_data in enumerate(test_cases, 1):
        print(f"\n   测试 {i}: {test_data['prompt'][:30]}...")

        try:
            start_time = time.time()
            response = requests.post(
                f"{base_url}/understand",
                json=test_data,
                timeout=300,  # 5分钟超时
            )

            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    print("   ✅ 理解成功!")
                    print(f"   📝 响应文本: {result.get('text', '')[:100]}...")
                    print(f"   ⏱️ 耗时: {time.time() - start_time:.2f} 秒")

                    # 显示元数据
                    metadata = result.get("metadata", {})
                    print(f"   🤖 模型: {metadata.get('model', 'Unknown')}")
                    print(f"   🎯 提示词: {metadata.get('prompt', 'N/A')}")
                    print(f"   📐 图像尺寸: {metadata.get('image_size', 'N/A')}")

                else:
                    print(f"   ❌ 理解失败: {result.get('error')}")
            else:
                print(f"   ❌ API请求失败: {response.status_code}")
                print(f"   响应: {response.text}")

        except requests.exceptions.Timeout:
            print("   ⏰ 请求超时 (超过5分钟)")
        except Exception as e:
            print(f"   ❌ 测试异常: {e}")

    print("\n🎉 图片理解功能测试完成!")
    return True


def test_queue_status():
    """测试队列状态"""
    base_url = "http://localhost:8000"

    print("\n4. 检查队列状态...")
    try:
        response = requests.get(f"{base_url}/queue/size", timeout=5)
        if response.status_code == 200:
            queue_data = response.json()
            print(f"   📊 当前队列大小: {queue_data.get('queue_size', 0)}")

        response = requests.get(f"{base_url}/queue/pending", timeout=5)
        if response.status_code == 200:
            pending_data = response.json()
            print(f"   ⏳ 待处理请求: {pending_data.get('pending_count', 0)}")

    except Exception as e:
        print(f"   ⚠️ 队列状态检查失败: {e}")


def test_model_info():
    """测试模型信息"""
    base_url = "http://localhost:8000"

    print("\n5. 检查模型信息...")
    try:
        response = requests.get(f"{base_url}/models/info", timeout=5)
        if response.status_code == 200:
            model_data = response.json()
            print(
                f"   🤖 图片理解模型: {model_data.get('models', {}).get('image_understanding', 'Unknown')}"
            )
            print(f"   📱 设备: {model_data.get('device', 'Unknown')}")
            print(f"   💾 缓存目录: {model_data.get('cache_dir', 'Unknown')}")
        else:
            print(f"   ⚠️ 模型信息获取失败: {response.status_code}")
    except Exception as e:
        print(f"   ⚠️ 模型信息检查失败: {e}")


def test_websocket_understanding():
    """测试WebSocket图片理解功能"""
    print("\n6. 测试WebSocket图片理解...")
    print("   ℹ️ WebSocket测试需要手动连接，请使用以下代码:")
    print(
        """
    import asyncio
    import websockets
    import json
    import base64

    async def test_websocket():
        uri = "ws://localhost:8000/ws"
        async with websockets.connect(uri) as websocket:
            # 发送图片理解请求
            message = {
                "type": "understand",
                "data": {
                    "image": "your_base64_image_here",
                    "prompt": "What do you see?",
                    "max_tokens": 256,
                    "temperature": 0.7
                }
            }
            await websocket.send(json.dumps(message))
            response = await websocket.recv()
            print("WebSocket response:", response)

    asyncio.run(test_websocket())
    """
    )


if __name__ == "__main__":
    print("🚀 混元服务图片理解功能测试")
    print("=" * 50)

    # 检查环境变量
    service_mode = os.environ.get("SERVICE_MODE", "text_to_image")
    if service_mode != "image_understanding":
        print(f"⚠️ 当前服务模式: {service_mode}")
        print("请设置环境变量: export SERVICE_MODE=image_understanding")
        print("然后重启服务: python start_service_improved.py")
        print()

    # 运行测试
    success = test_image_understanding_api()
    test_queue_status()
    test_model_info()
    test_websocket_understanding()

    if success:
        print("\n✅ 所有测试完成!")
        print("\n📚 其他有用的端点:")
        print("   - API文档: http://localhost:8000/docs")
        print("   - 健康检查: http://localhost:8000/health")
        print("   - 服务状态: http://localhost:8000/status")
        print("   - 模型信息: http://localhost:8000/models/info")
        print("\n🔧 切换到图片理解模式:")
        print("   export SERVICE_MODE=image_understanding")
        print("   python start_service_improved.py")
    else:
        print("\n❌ 测试失败，请检查服务状态和模式设置")
