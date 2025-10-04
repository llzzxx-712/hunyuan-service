#!/usr/bin/env python3
"""文生图示例脚本"""

import base64
import io
from datetime import datetime

import requests
from PIL import Image


def generate_image(
    prompt, width=512, height=512, steps=20, guidance_scale=7.5, negative_prompt=None
):
    """生成图片"""
    print("🎨 正在生成图片...")
    print(f"   提示词: {prompt}")
    print(f"   尺寸: {width}x{height}")
    print(f"   推理步数: {steps}")

    # 构建请求数据
    payload = {
        "prompt": prompt,
        "width": width,
        "height": height,
        "num_inference_steps": steps,
        "guidance_scale": guidance_scale,
    }

    if negative_prompt:
        payload["negative_prompt"] = negative_prompt
        print(f"   负面提示词: {negative_prompt}")

    try:
        # 发送请求
        response = requests.post(
            "http://localhost:8000/generate",
            json=payload,
            timeout=300,  # 5分钟超时
        )

        if response.status_code == 200:
            result = response.json()

            if result.get("success"):
                print("✅ 图片生成成功！")

                # 显示元数据
                metadata = result.get("metadata", {})
                print(f"   模型: {metadata.get('model', 'Unknown')}")
                print(f"   设备: {metadata.get('device', 'Unknown')}")
                print(f"   实际步数: {metadata.get('steps', 'Unknown')}")

                # 保存图片
                if result.get("image"):
                    # 解码base64图片
                    image_data = base64.b64decode(result["image"])
                    image = Image.open(io.BytesIO(image_data))

                    # 生成文件名
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"generated_{timestamp}.png"

                    # 保存图片
                    image.save(filename)
                    print(f"💾 图片已保存为: {filename}")
                    print(f"   图片尺寸: {image.size}")

                    return filename
                else:
                    print("❌ 响应中没有图片数据")
                    return None
            else:
                print(f"❌ 生成失败: {result.get('error')}")
                return None
        else:
            print(f"❌ HTTP错误: {response.status_code}")
            print(f"   响应: {response.text}")
            return None

    except requests.exceptions.Timeout:
        print("⏰ 请求超时，生成可能需要更长时间")
        return None
    except Exception as e:
        print(f"❌ 生成异常: {e}")
        return None


def main():
    """主函数 - 演示不同的生成示例"""
    print("🎨 HunyuanDiT 文生图示例")
    print("=" * 50)

    # 检查服务状态
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code != 200:
            print("❌ 服务未运行，请先启动服务")
            print("   运行: bash start_real_models_fixed.sh")
            return
        print("✅ 服务运行正常")
    except Exception:
        print("❌ 无法连接到服务，请确保服务已启动")
        return

    # 示例1: 基础风景图
    print("\n" + "=" * 20 + " 示例1: 风景图 " + "=" * 20)
    filename1 = generate_image(
        prompt="A beautiful sunset over mountains, golden hour, peaceful landscape, high quality, detailed",
        width=512,
        height=512,
        steps=15,
    )

    # 示例2: 动物肖像
    print("\n" + "=" * 20 + " 示例2: 动物肖像 " + "=" * 20)
    filename2 = generate_image(
        prompt="A majestic lion portrait, detailed fur, golden eyes, professional photography",
        negative_prompt="blurry, low quality, distorted",
        width=512,
        height=512,
        steps=20,
    )

    # 示例3: 艺术风格
    print("\n" + "=" * 20 + " 示例3: 艺术风格 " + "=" * 20)
    filename3 = generate_image(
        prompt="A cyberpunk city at night, neon lights, futuristic buildings, digital art style",
        negative_prompt="realistic, photography",
        width=768,
        height=512,
        steps=25,
        guidance_scale=8.0,
    )

    # 总结
    print("\n" + "=" * 50)
    print("🎉 生成完成！")
    generated_files = [f for f in [filename1, filename2, filename3] if f]
    if generated_files:
        print(f"✅ 成功生成 {len(generated_files)} 张图片:")
        for filename in generated_files:
            print(f"   📁 {filename}")
    else:
        print("❌ 没有成功生成图片")


if __name__ == "__main__":
    main()
