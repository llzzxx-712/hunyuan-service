#!/usr/bin/env python3
"""完整系统验证脚本"""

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


class SystemValidator:
    """系统验证器"""

    def __init__(self):
        self.results: list[tuple[str, bool, str]] = []
        self.setup_environment()

    def setup_environment(self):
        """设置环境变量"""
        os.environ["HF_HOME"] = str(Path("./models").absolute())
        os.environ["TRANSFORMERS_CACHE"] = str(Path("./models").absolute())
        os.environ["HF_HUB_OFFLINE"] = "1"
        os.environ["TRANSFORMERS_OFFLINE"] = "1"
        os.environ["SERVICE_MODE"] = "text_to_image"
        os.environ["OFFLINE_MODE"] = "false"
        os.environ["USE_PLACEHOLDER_MODELS"] = "false"
        os.environ["DISABLE_MODEL_DOWNLOAD"] = "true"

    def add_result(self, test_name: str, success: bool, message: str = ""):
        """添加测试结果"""
        self.results.append((test_name, success, message))
        status = "✅ PASS" if success else "❌ FAIL"
        logger.info(f"{status} - {test_name}: {message}")

    def validate_project_structure(self) -> bool:
        """验证项目结构"""
        logger.info("Validating project structure...")

        required_files = [
            "pyproject.toml",
            "src/hunyuan_service/__init__.py",
            "src/hunyuan_service/app.py",
            "src/hunyuan_service/config.py",
            "src/hunyuan_service/core/model_manager.py",
            "src/hunyuan_service/core/queue_manager.py",
            "src/hunyuan_service/api/http_routes.py",
            "src/hunyuan_service/api/websocket_routes.py",
            "src/hunyuan_service/models/schemas.py",
            "Dockerfile",
            "docker-compose.yml",
        ]

        missing_files = []
        for file_path in required_files:
            if not Path(file_path).exists():
                missing_files.append(file_path)

        if missing_files:
            self.add_result(
                "Project Structure", False, f"Missing files: {missing_files}"
            )
            return False
        else:
            self.add_result("Project Structure", True, "All required files present")
            return True

    def validate_dependencies(self) -> bool:
        """验证依赖项"""
        logger.info("Validating dependencies...")

        required_packages = [
            "fastapi",
            "uvicorn",
            "pydantic",
            "transformers",
            "torch",
            "diffusers",
            "pillow",
            "numpy",
        ]

        missing_packages = []
        for package in required_packages:
            try:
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

    def validate_model_files(self) -> bool:
        """验证模型文件"""
        logger.info("Validating model files...")

        models_dir = Path("./models")
        if not models_dir.exists():
            self.add_result("Model Files", False, "Models directory not found")
            return False

        # 检查Qwen模型
        qwen_path = models_dir / "models--Qwen--Qwen2.5-VL-3B-Instruct"
        qwen_exists = qwen_path.exists()

        # 检查HunyuanDiT模型
        hunyuan_path = (
            models_dir / "models--Tencent-Hunyuan--HunyuanDiT-v1.1-Diffusers-Distilled"
        )
        hunyuan_exists = hunyuan_path.exists()

        if qwen_exists and hunyuan_exists:
            self.add_result(
                "Model Files", True, "Both Qwen and HunyuanDiT models found"
            )
            return True
        else:
            missing = []
            if not qwen_exists:
                missing.append("Qwen2.5-VL-3B")
            if not hunyuan_exists:
                missing.append("HunyuanDiT")
            self.add_result("Model Files", False, f"Missing models: {missing}")
            return False

    def validate_configuration(self) -> bool:
        """验证配置"""
        logger.info("Validating configuration...")

        try:
            from hunyuan_service.config import settings

            # 检查关键配置
            checks = [
                (
                    settings.service_mode in ["text_to_image", "image_understanding"],
                    "Valid service mode",
                ),
                (Path(settings.cache_dir).exists(), "Cache directory exists"),
                (settings.port > 0 and settings.port < 65536, "Valid port number"),
            ]

            failed_checks = [desc for check, desc in checks if not check]

            if failed_checks:
                self.add_result(
                    "Configuration", False, f"Failed checks: {failed_checks}"
                )
                return False
            else:
                self.add_result(
                    "Configuration", True, f"Service mode: {settings.service_mode}"
                )
                return True

        except Exception as e:
            self.add_result("Configuration", False, f"Configuration error: {e}")
            return False

    async def validate_model_manager(self) -> bool:
        """验证模型管理器"""
        logger.info("Validating model manager...")

        try:
            from hunyuan_service.core.model_manager import ModelManager

            model_manager = ModelManager()

            # 检查基本属性
            if not hasattr(model_manager, "device"):
                self.add_result("Model Manager", False, "Missing device attribute")
                return False

            if not hasattr(model_manager, "model_cache_dir"):
                self.add_result(
                    "Model Manager", False, "Missing cache directory attribute"
                )
                return False

            # 测试模型信息获取
            model_info = model_manager.get_model_info()
            if not isinstance(model_info, dict):
                self.add_result("Model Manager", False, "Invalid model info format")
                return False

            self.add_result("Model Manager", True, f"Device: {model_manager.device}")
            return True

        except Exception as e:
            self.add_result("Model Manager", False, f"Model manager error: {e}")
            return False

    async def validate_queue_manager(self) -> bool:
        """验证队列管理器"""
        logger.info("Validating queue manager...")

        try:
            from hunyuan_service.core.queue_manager import QueueManager

            queue_manager = QueueManager()

            # 检查基本方法
            if not hasattr(queue_manager, "get_queue_size"):
                self.add_result("Queue Manager", False, "Missing get_queue_size method")
                return False

            if not hasattr(queue_manager, "start_processing"):
                self.add_result(
                    "Queue Manager", False, "Missing start_processing method"
                )
                return False

            # 测试队列大小获取
            queue_size = queue_manager.get_queue_size()
            if not isinstance(queue_size, int):
                self.add_result("Queue Manager", False, "Invalid queue size type")
                return False

            self.add_result("Queue Manager", True, f"Queue size: {queue_size}")
            return True

        except Exception as e:
            self.add_result("Queue Manager", False, f"Queue manager error: {e}")
            return False

    def validate_api_schemas(self) -> bool:
        """验证API模式"""
        logger.info("Validating API schemas...")

        try:
            from hunyuan_service.models.schemas import (
                ImageUnderstandingRequest,
                TextToImageRequest,
            )

            # 测试创建请求对象
            text_request = TextToImageRequest(prompt="test prompt")
            if not hasattr(text_request, "prompt"):
                self.add_result(
                    "API Schemas", False, "TextToImageRequest missing prompt"
                )
                return False

            image_request = ImageUnderstandingRequest(
                image="test_image", prompt="test prompt"
            )
            if not hasattr(image_request, "image"):
                self.add_result(
                    "API Schemas", False, "ImageUnderstandingRequest missing image"
                )
                return False

            self.add_result("API Schemas", True, "All schemas valid")
            return True

        except Exception as e:
            self.add_result("API Schemas", False, f"Schema error: {e}")
            return False

    def validate_fastapi_app(self) -> bool:
        """验证FastAPI应用"""
        logger.info("Validating FastAPI app...")

        try:
            from hunyuan_service.app import app

            # 检查应用属性
            if not hasattr(app, "routes"):
                self.add_result("FastAPI App", False, "Missing routes")
                return False

            # 检查路由数量
            route_count = len(app.routes)
            if route_count < 5:  # 至少应该有几个基本路由
                self.add_result("FastAPI App", False, f"Too few routes: {route_count}")
                return False

            self.add_result("FastAPI App", True, f"Routes count: {route_count}")
            return True

        except Exception as e:
            self.add_result("FastAPI App", False, f"FastAPI app error: {e}")
            return False

    def validate_docker_config(self) -> bool:
        """验证Docker配置"""
        logger.info("Validating Docker configuration...")

        dockerfile_path = Path("Dockerfile")
        compose_path = Path("docker-compose.yml")

        if not dockerfile_path.exists():
            self.add_result("Docker Config", False, "Dockerfile not found")
            return False

        if not compose_path.exists():
            self.add_result("Docker Config", False, "docker-compose.yml not found")
            return False

        # 检查Dockerfile内容
        with open(dockerfile_path) as f:
            dockerfile_content = f.read()

        required_dockerfile_elements = [
            "FROM python:3.10",
            "COPY pyproject.toml",
            "EXPOSE 8000",
            "CMD",
        ]

        missing_elements = [
            elem
            for elem in required_dockerfile_elements
            if elem not in dockerfile_content
        ]

        if missing_elements:
            self.add_result(
                "Docker Config",
                False,
                f"Missing Dockerfile elements: {missing_elements}",
            )
            return False

        self.add_result("Docker Config", True, "Docker configuration valid")
        return True

    def validate_code_quality(self) -> bool:
        """验证代码质量"""
        logger.info("Validating code quality...")

        # 检查pyproject.toml中的工具配置
        pyproject_path = Path("pyproject.toml")
        if not pyproject_path.exists():
            self.add_result("Code Quality", False, "pyproject.toml not found")
            return False

        with open(pyproject_path) as f:
            pyproject_content = f.read()

        quality_tools = ["ruff", "pytest"]
        missing_tools = [
            tool for tool in quality_tools if tool not in pyproject_content
        ]

        if missing_tools:
            self.add_result(
                "Code Quality", False, f"Missing quality tools: {missing_tools}"
            )
            return False

        self.add_result("Code Quality", True, "Code quality tools configured")
        return True

    async def run_all_validations(self) -> dict[str, Any]:
        """运行所有验证"""
        logger.info("Starting complete system validation...")
        logger.info("=" * 60)

        # 同步验证
        sync_validations = [
            ("Project Structure", self.validate_project_structure),
            ("Dependencies", self.validate_dependencies),
            ("Model Files", self.validate_model_files),
            ("Configuration", self.validate_configuration),
            ("API Schemas", self.validate_api_schemas),
            ("FastAPI App", self.validate_fastapi_app),
            ("Docker Config", self.validate_docker_config),
            ("Code Quality", self.validate_code_quality),
        ]

        # 异步验证
        async_validations = [
            ("Model Manager", self.validate_model_manager),
            ("Queue Manager", self.validate_queue_manager),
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
        logger.info("SYSTEM VALIDATION SUMMARY")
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
            logger.info("\n🎉 SYSTEM VALIDATION PASSED!")
            logger.info("The system is ready for deployment.")
        elif report["success_rate"] >= 70:
            logger.info("\n⚠️ SYSTEM VALIDATION PARTIALLY PASSED")
            logger.info("Some issues found, but system may still be functional.")
        else:
            logger.info("\n❌ SYSTEM VALIDATION FAILED")
            logger.info("Critical issues found. Please fix before deployment.")


async def main():
    """主函数"""
    validator = SystemValidator()

    try:
        report = await validator.run_all_validations()
        validator.print_summary(report)

        # 保存报告
        report_path = Path("validation_report.json")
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
