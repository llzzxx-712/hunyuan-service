#!/usr/bin/env python3
"""测试文生图功能的完整脚本"""

import base64
import time

import requests


def test_text_to_image_api():
    """测试文生图HTTP API"""
    base_url = "http://localhost:8000"

    print("🎨 开始测试文生图功能...")

    # 1. 检查服务状态
    print("\n1. 检查服务状态...")
    try:
        response = requests.get(f"{base_url}/status", timeout=5)
        if response.status_code == 200:
            status_data = response.json()
            print(f"✅ 服务状态: {status_data['status']}")
            print(f"   服务模式: {status_data['mode']}")
            print(f"   队列大小: {status_data['queue_size']}")
        else:
            print(f"❌ 服务状态检查失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 服务连接失败: {e}")
        return False

    # 2. 测试文生图API
    print("\n2. 测试文生图API...")

    # 准备测试数据
    test_prompts = [
        {
            "prompt": "A beautiful sunset over mountains",
            "width": 512,
            "height": 512,
            "num_inference_steps": 20,
            "guidance_scale": 7.5,
        },
        {
            "prompt": "A cute cat sitting on a windowsill",
            "width": 512,
            "height": 512,
            "negative_prompt": "blurry, low quality",
            "seed": 42,
        },
    ]

    for i, test_data in enumerate(test_prompts, 1):
        print(f"\n   测试 {i}: {test_data['prompt'][:30]}...")

        try:
            start_time = time.time()
            response = requests.post(
                f"{base_url}/generate",
                json=test_data,
                timeout=300,  # 5分钟超时
            )

            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    print("   ✅ 生成成功!")
                    print(f"   📊 图像大小: {len(result.get('image', ''))} 字符")
                    print(f"   ⏱️ 耗时: {time.time() - start_time:.2f} 秒")

                    # 保存图像（可选）
                    if result.get("image"):
                        save_image(result["image"], f"generated_image_{i}.png")

                    # 显示元数据
                    metadata = result.get("metadata", {})
                    print(f"   🤖 模型: {metadata.get('model', 'Unknown')}")
                    print(f"   🎯 提示词: {metadata.get('prompt', 'N/A')}")
                    print(
                        f"   📐 尺寸: {metadata.get('width', 'N/A')}x{metadata.get('height', 'N/A')}"
                    )

                else:
                    print(f"   ❌ 生成失败: {result.get('error')}")
            else:
                print(f"   ❌ API请求失败: {response.status_code}")
                print(f"   响应: {response.text}")

        except requests.exceptions.Timeout:
            print("   ⏰ 请求超时 (超过5分钟)")
        except Exception as e:
            print(f"   ❌ 测试异常: {e}")

    print("\n🎉 文生图功能测试完成!")
    return True


def save_image(base64_image: str, filename: str):
    """保存base64图像到文件"""
    try:
        image_data = base64.b64decode(base64_image)
        with open(filename, "wb") as f:
            f.write(image_data)
        print(f"   💾 图像已保存: {filename}")
    except Exception as e:
        print(f"   ⚠️ 保存图像失败: {e}")


def test_queue_status():
    """测试队列状态"""
    base_url = "http://localhost:8000"

    print("\n3. 检查队列状态...")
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


if __name__ == "__main__":
    print("🚀 混元服务文生图功能测试")
    print("=" * 50)

    # 运行测试
    success = test_text_to_image_api()
    test_queue_status()

    if success:
        print("\n✅ 所有测试完成!")
        print("\n📚 其他有用的端点:")
        print("   - API文档: http://localhost:8000/docs")
        print("   - 健康检查: http://localhost:8000/health")
        print("   - 服务状态: http://localhost:8000/status")
        print("   - 模型信息: http://localhost:8000/models/info")
    else:
        print("\n❌ 测试失败，请检查服务状态")
