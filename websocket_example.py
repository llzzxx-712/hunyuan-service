#!/usr/bin/env python3
"""WebSocket 文生图示例"""

import asyncio
import base64
import io
import json
from datetime import datetime

import websockets
from PIL import Image


async def generate_via_websocket(prompt, width=512, height=512, steps=20):
    """通过WebSocket生成图片"""
    uri = "ws://localhost:8000/ws"

    try:
        print(f"🔌 连接到 WebSocket: {uri}")
        async with websockets.connect(uri) as websocket:
            # 等待连接确认
            welcome = await websocket.recv()
            welcome_data = json.loads(welcome)
            print(f"✅ 连接成功: {welcome_data['data']['message']}")
            print(f"   客户端ID: {welcome_data['data']['client_id']}")
            print(f"   服务模式: {welcome_data['data']['service_mode']}")

            # 发送生成请求
            request = {
                "type": "generate",
                "data": {
                    "prompt": prompt,
                    "width": width,
                    "height": height,
                    "num_inference_steps": steps,
                },
            }

            print("📤 发送生成请求...")
            print(f"   提示词: {prompt}")
            await websocket.send(json.dumps(request))

            # 等待响应
            while True:
                response = await websocket.recv()
                data = json.loads(response)

                message_type = data.get("type")
                message_data = data.get("data", {})

                if message_type == "generation_started":
                    print("🎨 开始生成图片...")
                    print(f"   请求ID: {message_data.get('request_id')}")

                elif message_type == "generation_complete":
                    print("✅ 图片生成完成！")

                    # 保存图片
                    if message_data.get("image"):
                        image_data = base64.b64decode(message_data["image"])
                        image = Image.open(io.BytesIO(image_data))

                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        filename = f"websocket_generated_{timestamp}.png"
                        image.save(filename)

                        print(f"💾 图片已保存为: {filename}")
                        print(f"   图片尺寸: {image.size}")

                        # 显示元数据
                        metadata = message_data.get("metadata", {})
                        print(f"   模型: {metadata.get('model', 'Unknown')}")

                        return filename
                    else:
                        print("❌ 响应中没有图片数据")
                        return None

                elif message_type == "generation_failed":
                    print(f"❌ 生成失败: {message_data.get('error')}")
                    return None

                elif message_type == "error":
                    print(f"❌ 错误: {message_data.get('message')}")
                    return None

    except websockets.exceptions.ConnectionClosed:
        print("❌ WebSocket连接关闭")
        return None
    except Exception as e:
        print(f"❌ WebSocket错误: {e}")
        return None


async def main():
    """主函数"""
    print("🌐 WebSocket 文生图示例")
    print("=" * 40)

    # 示例生成
    examples = [
        {
            "prompt": "A serene mountain lake at dawn, misty atmosphere, reflection",
            "width": 512,
            "height": 512,
            "steps": 15,
        },
        {
            "prompt": "A magical forest with glowing mushrooms, fantasy art style",
            "width": 768,
            "height": 512,
            "steps": 20,
        },
    ]

    generated_files = []

    for i, example in enumerate(examples, 1):
        print(f"\n{'=' * 15} 示例 {i} {'=' * 15}")
        filename = await generate_via_websocket(**example)
        if filename:
            generated_files.append(filename)

        # 等待一下再进行下一个
        if i < len(examples):
            await asyncio.sleep(2)

    # 总结
    print(f"\n{'=' * 40}")
    print("🎉 WebSocket生成完成！")
    if generated_files:
        print(f"✅ 成功生成 {len(generated_files)} 张图片:")
        for filename in generated_files:
            print(f"   📁 {filename}")
    else:
        print("❌ 没有成功生成图片")


if __name__ == "__main__":
    asyncio.run(main())
