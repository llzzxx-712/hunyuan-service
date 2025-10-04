#!/usr/bin/env python3
"""测试API功能"""


import requests


def test_service():
    """测试服务功能"""
    base_url = "http://localhost:8000"

    print("🧪 开始测试服务功能...")

    # 1. 测试健康检查
    print("\n1. 测试健康检查...")
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print("✅ 健康检查通过")
            print(f"   响应: {response.json()}")
        else:
            print(f"❌ 健康检查失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 健康检查异常: {e}")
        return False

    # 2. 测试服务状态
    print("\n2. 测试服务状态...")
    try:
        response = requests.get(f"{base_url}/status", timeout=5)
        if response.status_code == 200:
            print("✅ 服务状态正常")
            print(f"   响应: {response.json()}")
        else:
            print(f"❌ 服务状态异常: {response.status_code}")
    except Exception as e:
        print(f"❌ 服务状态异常: {e}")

    # 3. 测试模型信息
    print("\n3. 测试模型信息...")
    try:
        response = requests.get(f"{base_url}/models/info", timeout=5)
        if response.status_code == 200:
            print("✅ 模型信息获取成功")
            print(f"   响应: {response.json()}")
        else:
            print(f"❌ 模型信息获取失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 模型信息获取异常: {e}")

    # 4. 测试文生图API
    print("\n4. 测试文生图API...")
    try:
        payload = {
            "prompt": "a beautiful sunset over the ocean",
            "width": 512,
            "height": 512,
        }
        response = requests.post(f"{base_url}/generate", json=payload, timeout=30)
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✅ 文生图API测试成功")
                print(f"   图像大小: {len(result.get('image', ''))} 字符")
                print(f"   模型: {result.get('metadata', {}).get('model', 'Unknown')}")
            else:
                print(f"❌ 文生图API返回错误: {result.get('error')}")
        else:
            print(f"❌ 文生图API请求失败: {response.status_code}")
            print(f"   响应: {response.text}")
    except Exception as e:
        print(f"❌ 文生图API异常: {e}")

    # 5. 测试API文档
    print("\n5. 测试API文档...")
    try:
        response = requests.get(f"{base_url}/docs", timeout=5)
        if response.status_code == 200:
            print("✅ API文档可访问")
        else:
            print(f"❌ API文档访问失败: {response.status_code}")
    except Exception as e:
        print(f"❌ API文档访问异常: {e}")

    print("\n🎉 测试完成！")
    return True


if __name__ == "__main__":
    test_service()
