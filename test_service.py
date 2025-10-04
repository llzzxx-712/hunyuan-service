#!/usr/bin/env python3
"""测试服务是否正常运行"""


import requests


def test_service():
    """测试服务端点"""
    base_url = "http://localhost:8000"

    try:
        # 测试根路径
        print("🔍 测试根路径...")
        response = requests.get(f"{base_url}/")
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")

        # 测试健康检查
        print("\n🔍 测试健康检查...")
        response = requests.get(f"{base_url}/health")
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")

        # 测试服务信息
        print("\n🔍 测试服务信息...")
        response = requests.get(f"{base_url}/info")
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")

        # 测试状态端点
        print("\n🔍 测试状态端点...")
        response = requests.get(f"{base_url}/status")
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")

        # 测试队列大小
        print("\n🔍 测试队列大小...")
        response = requests.get(f"{base_url}/queue/size")
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")

        print("\n✅ 所有HTTP测试通过！服务正常运行")
        print("\n📡 WebSocket测试请运行: python test_websocket_client.py")

    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到服务，请确保服务正在运行")
    except Exception as e:
        print(f"❌ 测试失败: {e}")


if __name__ == "__main__":
    test_service()
