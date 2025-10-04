#!/usr/bin/env python3
"""交互式文生图脚本"""

import base64
import io
from datetime import datetime

import requests
from PIL import Image


def check_service():
    """检查服务状态"""
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        return response.status_code == 200
    except Exception:
        return False


def get_model_info():
    """获取模型信息"""
    try:
        response = requests.get("http://localhost:8000/models/info", timeout=5)
        if response.status_code == 200:
            return response.json()
    except Exception:
        pass
    return None


def generate_image_interactive():
    """交互式生成图片"""
    print("🎨 HunyuanDiT 交互式文生图")
    print("=" * 50)

    # 检查服务
    if not check_service():
        print("❌ 服务未运行！")
        print("请先运行: bash start_real_models_fixed.sh")
        return

    print("✅ 服务运行正常")

    # 显示模型信息
    model_info = get_model_info()
    if model_info:
        print(
            f"🤖 当前模型: {model_info.get('models', {}).get('text_to_image', 'Unknown')}"
        )
        print(f"🖥️  设备: {model_info.get('device', 'Unknown')}")

    print("\n" + "=" * 50)

    while True:
        print("\n🎯 请输入生成参数:")

        # 获取用户输入
        prompt = input("📝 提示词 (必填): ").strip()
        if not prompt:
            print("❌ 提示词不能为空")
            continue

        negative_prompt = input("🚫 负面提示词 (可选，直接回车跳过): ").strip()

        # 尺寸选择
        print("\n📐 选择图片尺寸:")
        print("1. 512x512 (正方形)")
        print("2. 768x512 (宽屏)")
        print("3. 512x768 (竖屏)")
        print("4. 自定义")

        size_choice = input("选择 (1-4): ").strip()

        if size_choice == "1":
            width, height = 512, 512
        elif size_choice == "2":
            width, height = 768, 512
        elif size_choice == "3":
            width, height = 512, 768
        elif size_choice == "4":
            try:
                width = int(input("宽度: "))
                height = int(input("高度: "))
            except ValueError:
                print("❌ 无效的尺寸，使用默认 512x512")
                width, height = 512, 512
        else:
            width, height = 512, 512

        # 质量设置
        print("\n⚙️ 选择生成质量:")
        print("1. 快速 (10步)")
        print("2. 标准 (20步)")
        print("3. 高质量 (30步)")

        quality_choice = input("选择 (1-3): ").strip()

        if quality_choice == "1":
            steps = 10
        elif quality_choice == "3":
            steps = 30
        else:
            steps = 20

        # 构建请求
        payload = {
            "prompt": prompt,
            "width": width,
            "height": height,
            "num_inference_steps": steps,
            "guidance_scale": 7.5,
        }

        if negative_prompt:
            payload["negative_prompt"] = negative_prompt

        # 显示生成信息
        print("\n🎨 开始生成...")
        print(f"   提示词: {prompt}")
        if negative_prompt:
            print(f"   负面提示词: {negative_prompt}")
        print(f"   尺寸: {width}x{height}")
        print(f"   推理步数: {steps}")
        print(f"   预计耗时: {steps * 2}-{steps * 4} 秒")

        try:
            # 发送请求
            response = requests.post(
                "http://localhost:8000/generate", json=payload, timeout=300
            )

            if response.status_code == 200:
                result = response.json()

                if result.get("success"):
                    print("✅ 生成成功！")

                    # 保存图片
                    if result.get("image"):
                        image_data = base64.b64decode(result["image"])
                        image = Image.open(io.BytesIO(image_data))

                        # 生成文件名
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        safe_prompt = "".join(
                            c
                            for c in prompt[:20]
                            if c.isalnum() or c in (" ", "-", "_")
                        ).rstrip()
                        safe_prompt = safe_prompt.replace(" ", "_")
                        filename = f"generated_{safe_prompt}_{timestamp}.png"

                        image.save(filename)
                        print(f"💾 图片已保存为: {filename}")

                        # 显示元数据
                        metadata = result.get("metadata", {})
                        print("📊 生成信息:")
                        print(f"   模型: {metadata.get('model', 'Unknown')}")
                        print(f"   设备: {metadata.get('device', 'Unknown')}")
                        print(f"   实际尺寸: {image.size}")
                    else:
                        print("❌ 响应中没有图片数据")
                else:
                    print(f"❌ 生成失败: {result.get('error')}")
            else:
                print(f"❌ HTTP错误: {response.status_code}")

        except requests.exceptions.Timeout:
            print("⏰ 请求超时，请尝试减少推理步数")
        except Exception as e:
            print(f"❌ 生成异常: {e}")

        # 询问是否继续
        print("\n" + "=" * 50)
        continue_choice = input("🔄 是否继续生成? (y/n): ").strip().lower()
        if continue_choice not in ["y", "yes", "是"]:
            break

    print("👋 感谢使用 HunyuanDiT 文生图服务！")


if __name__ == "__main__":
    generate_image_interactive()
