#!/usr/bin/env python3
"""验证图片理解系统的完整脚本"""

import asyncio
import json
import logging
import os
import sys
from pathlib import Path
from typing import Any

# 添加src目录到Python路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

# 设置日志
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class ImageUnderstandingValidator:
    """图片理解系统验证器"""

    def __init__(self):
        self.results: list[tuple[str, bool, str]] = []
        self.setup_environment()

    def setup_environment(self):
        """设置环境变量"""
        logger.info("Setting up environment for image understanding validation...")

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

    def add_result(self, test_name: str, success: bool, message: str = ""):
        """添加测试结果"""
        self.results.append((test_name, success, message))
        status = "✅ PASS" if success else "❌ FAIL"
        logger.info(f"{status} - {test_name}: {message}")

    def validate_environment(self) -> bool:
        """验证环境配置"""
        logger.info("Validating environment configuration...")

        try:
            # 检查环境变量
            service_mode = os.environ.get("SERVICE_MODE")
            if service_mode != "image_understanding":
                self.add_result(
                    "Environment", False, f"Wrong service mode: {service_mode}"
                )
                return False

            # 检查缓存目录
            cache_dir = Path("./models")
            if not cache_dir.exists():
                self.add_result("Environment", False, "Models directory not found")
                return False

            # 检查Qwen模型
            qwen_path = cache_dir / "models--Qwen--Qwen2.5-VL-3B-Instruct"
            if not qwen_path.exists():
                self.add_result("Environment", False, "Qwen2.5-VL model not found")
                return False

            self.add_result("Environment", True, "Environment configuration valid")
            return True

        except Exception as e:
            self.add_result("Environment", False, f"Environment validation error: {e}")
            return False

    def validate_dependencies(self) -> bool:
        """验证依赖项"""
        logger.info("Validating dependencies for image understanding...")

        required_packages = ["transformers", "torch", "PIL", "fastapi", "pydantic"]

        missing_packages = []
        for package in required_packages:
            try:
                if package == "PIL":
                    import PIL  # noqa: F401
                else:
                    __import__(package)
            except ImportError:
                missing_packages.append(package)

        if missing_packages:
            self.add_result(
                "Dependencies", False, f"Missing packages: {missing_packages}"
            )
            return False
        else:
            self.add_result("Dependencies", True, "All required packages available")
            return True

    async def validate_model_loading(self) -> bool:
        """验证模型加载"""
        logger.info("Validating model loading for image understanding...")

        try:
            from hunyuan_service.core.model_manager import ModelManager

            model_manager = ModelManager()
            logger.info(f"ModelManager created, device: {model_manager.device}")

            # 加载图片理解模型
            await model_manager.load_image_understanding_model()

            if model_manager.image_understanding_model is None:
                self.add_result(
                    "Model Loading", False, "Image understanding model is None"
                )
                return False

            # 获取模型信息
            model_info = model_manager.get_model_info()
            if not isinstance(model_info, dict):
                self.add_result("Model Loading", False, "Invalid model info format")
                return False

            self.add_result(
                "Model Loading", True, f"Model loaded on device: {model_manager.device}"
            )
            return True

        except Exception as e:
            self.add_result("Model Loading", False, f"Model loading error: {e}")
            return False

    async def validate_image_understanding_functionality(self) -> bool:
        """验证图片理解功能"""
        logger.info("Validating image understanding functionality...")

        try:
            import base64
            import io

            from hunyuan_service.core.model_manager import ModelManager
            from PIL import Image

            model_manager = ModelManager()
            await model_manager.load_image_understanding_model()

            # 创建测试图像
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
                self.add_result(
                    "Image Understanding",
                    True,
                    "Image understanding functionality works",
                )
                logger.info(f"Response: {result.get('text', '')[:100]}...")
                return True
            else:
                self.add_result(
                    "Image Understanding",
                    False,
                    f"Functionality failed: {result.get('error')}",
                )
                return False

        except Exception as e:
            self.add_result("Image Understanding", False, f"Functionality error: {e}")
            return False

    async def validate_queue_processing(self) -> bool:
        """验证队列处理"""
        logger.info("Validating queue processing for image understanding...")

        try:
            import base64
            import io

            from hunyuan_service.core.queue_manager import QueueManager
            from hunyuan_service.models.schemas import ImageUnderstandingRequest
            from PIL import Image

            queue_manager = QueueManager()
            await queue_manager.start_processing()

            # 创建测试请求
            test_img = Image.new("RGB", (256, 256), color="lightblue")
            buffer = io.BytesIO()
            test_img.save(buffer, format="PNG")
            test_image_base64 = base64.b64encode(buffer.getvalue()).decode()

            request = ImageUnderstandingRequest(
                image=test_image_base64,
                prompt="What do you see in this image?",
                max_tokens=128,
                temperature=0.7,
            )

            # 添加请求到队列
            request_id = await queue_manager.add_image_understanding_request(request)

            # 等待结果
            result = await queue_manager.get_result(request_id)

            await queue_manager.stop_processing()

            if result.get("success"):
                self.add_result(
                    "Queue Processing", True, "Queue processing works correctly"
                )
                return True
            else:
                self.add_result(
                    "Queue Processing",
                    False,
                    f"Queue processing failed: {result.get('error')}",
                )
                return False

        except Exception as e:
            self.add_result("Queue Processing", False, f"Queue processing error: {e}")
            return False

    def validate_api_schemas(self) -> bool:
        """验证API模式"""
        logger.info("Validating API schemas for image understanding...")

        try:
            from hunyuan_service.models.schemas import (
                ImageUnderstandingRequest,
                ImageUnderstandingResponse,
            )

            # 测试创建请求对象
            request = ImageUnderstandingRequest(
                image="test_image_base64", prompt="test prompt"
            )

            if not hasattr(request, "image") or not hasattr(request, "prompt"):
                self.add_result(
                    "API Schemas",
                    False,
                    "ImageUnderstandingRequest missing required fields",
                )
                return False

            # 测试响应对象
            response = ImageUnderstandingResponse(success=True, text="test response")

            if not hasattr(response, "success") or not hasattr(response, "text"):
                self.add_result(
                    "API Schemas",
                    False,
                    "ImageUnderstandingResponse missing required fields",
                )
                return False

            self.add_result(
                "API Schemas", True, "All schemas valid for image understanding"
            )
            return True

        except Exception as e:
            self.add_result("API Schemas", False, f"Schema error: {e}")
            return False

    async def run_all_validations(self) -> dict[str, Any]:
        """运行所有验证"""
        logger.info("Starting image understanding system validation...")
        logger.info("=" * 60)

        # 同步验证
        sync_validations = [
            ("Environment", self.validate_environment),
            ("Dependencies", self.validate_dependencies),
            ("API Schemas", self.validate_api_schemas),
        ]

        # 异步验证
        async_validations = [
            ("Model Loading", self.validate_model_loading),
            ("Image Understanding", self.validate_image_understanding_functionality),
            ("Queue Processing", self.validate_queue_processing),
        ]

        # 运行同步验证
        for name, validation_func in sync_validations:
            logger.info(f"\n--- {name} ---")
            try:
                validation_func()
            except Exception as e:
                self.add_result(name, False, f"Validation error: {e}")

        # 运行异步验证
        for name, validation_func in async_validations:
            logger.info(f"\n--- {name} ---")
            try:
                await validation_func()
            except Exception as e:
                self.add_result(name, False, f"Validation error: {e}")

        # 统计结果
        total_tests = len(self.results)
        passed_tests = sum(1 for _, success, _ in self.results if success)
        failed_tests = total_tests - passed_tests

        # 生成报告
        report = {
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": failed_tests,
            "success_rate": (passed_tests / total_tests * 100)
            if total_tests > 0
            else 0,
            "results": [
                {"test_name": name, "success": success, "message": message}
                for name, success, message in self.results
            ],
        }

        return report

    def print_summary(self, report: dict[str, Any]):
        """打印验证摘要"""
        logger.info("\n" + "=" * 60)
        logger.info("IMAGE UNDERSTANDING SYSTEM VALIDATION SUMMARY")
        logger.info("=" * 60)

        logger.info(f"Total Tests: {report['total_tests']}")
        logger.info(f"Passed: {report['passed_tests']}")
        logger.info(f"Failed: {report['failed_tests']}")
        logger.info(f"Success Rate: {report['success_rate']:.1f}%")

        if report["failed_tests"] > 0:
            logger.info("\n❌ FAILED TESTS:")
            for result in report["results"]:
                if not result["success"]:
                    logger.info(f"  - {result['test_name']}: {result['message']}")

        if report["success_rate"] >= 90:
            logger.info("\n🎉 IMAGE UNDERSTANDING SYSTEM VALIDATION PASSED!")
            logger.info("The image understanding system is ready for use.")
        elif report["success_rate"] >= 70:
            logger.info("\n⚠️ IMAGE UNDERSTANDING SYSTEM VALIDATION PARTIALLY PASSED")
            logger.info("Some issues found, but system may still be functional.")
        else:
            logger.info("\n❌ IMAGE UNDERSTANDING SYSTEM VALIDATION FAILED")
            logger.info("Critical issues found. Please fix before using.")


async def main():
    """主函数"""
    validator = ImageUnderstandingValidator()

    try:
        report = await validator.run_all_validations()
        validator.print_summary(report)

        # 保存报告
        report_path = Path("image_understanding_validation_report.json")
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

        logger.info(f"\nValidation report saved to: {report_path}")

        # 返回适当的退出码
        return 0 if report["success_rate"] >= 90 else 1

    except Exception as e:
        logger.error(f"Validation failed with exception: {e}")
        return 1


if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        logger.info("Validation interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Validation failed: {e}")
        sys.exit(1)
