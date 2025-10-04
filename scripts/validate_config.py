#!/usr/bin/env python3
"""Configuration validation script."""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from hunyuan_service.config import settings  # noqa: E402


def validate_configuration():
    """Validate service configuration."""
    print("🔍 Validating Hunyuan Service configuration...")
    print("=" * 50)

    # Basic configuration
    print(f"Service Mode: {settings.service_mode}")
    print(f"Host: {settings.host}")
    print(f"Port: {settings.port}")
    print(f"Debug: {settings.debug}")
    print(f"Log Level: {settings.log_level}")

    # Model configuration
    print("\nModel Configuration:")
    print(f"Cache Directory: {settings.cache_dir}")
    print(f"Cache Path: {settings.cache_path}")
    print(f"Hunyuan Model: {settings.hunyuan_model_name}")
    print(f"Qwen Model: {settings.qwen_model_name}")

    # HuggingFace configuration
    print("\nHuggingFace Configuration:")
    print(f"HF Token: {'Set' if settings.hf_token else 'Not set'}")
    print(f"HF Home: {os.environ.get('HF_HOME', 'Not set')}")
    print(f"Transformers Cache: {os.environ.get('TRANSFORMERS_CACHE', 'Not set')}")

    # Performance configuration
    print("\nPerformance Configuration:")
    print(f"Max Queue Size: {settings.max_queue_size}")
    print(f"Request Timeout: {settings.request_timeout}s")
    print(f"Model Timeout: {settings.model_timeout}s")
    print(f"Max Memory Usage: {settings.max_memory_usage * 100}%")
    print(f"Model Optimization: {settings.enable_model_optimization}")

    # Docker configuration
    print("\nDocker Configuration:")
    print(f"Docker Mode: {settings.is_docker_mode}")
    print(f"Volume Mount Path: {settings.volume_mount_path}")

    # Validate configuration
    print("\nValidation:")
    if settings.validate_configuration():
        print("✅ Configuration is valid")
        return True
    else:
        print("❌ Configuration validation failed")
        return False


def check_dependencies():
    """Check if all required dependencies are available."""
    print("\n🔍 Checking dependencies...")

    try:
        import torch

        print(f"✅ PyTorch: {torch.__version__}")
        print(f"   CUDA available: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"   CUDA version: {torch.version.cuda}")
    except ImportError:
        print("❌ PyTorch not installed")
        return False

    try:
        import transformers

        print(f"✅ Transformers: {transformers.__version__}")
    except ImportError:
        print("❌ Transformers not installed")
        return False

    try:
        from PIL import Image  # noqa: F401

        print("✅ Pillow (PIL) available")
    except ImportError:
        print("❌ Pillow not installed")
        return False

    try:
        import fastapi

        print(f"✅ FastAPI: {fastapi.__version__}")
    except ImportError:
        print("❌ FastAPI not installed")
        return False

    return True


def check_directories():
    """Check if required directories exist and are writable."""
    print("\n🔍 Checking directories...")

    # Check cache directory
    cache_path = settings.cache_path
    try:
        cache_path.mkdir(parents=True, exist_ok=True)
        print(f"✅ Cache directory: {cache_path}")

        # Test write permission
        test_file = cache_path / "test_write.tmp"
        test_file.write_text("test")
        test_file.unlink()
        print("✅ Cache directory is writable")
    except Exception as e:
        print(f"❌ Cache directory error: {e}")
        return False

    return True


def main():
    """Main validation function."""
    print("🚀 Hunyuan Service Configuration Validator")
    print("=" * 50)

    all_valid = True

    # Check dependencies
    if not check_dependencies():
        all_valid = False

    # Check directories
    if not check_directories():
        all_valid = False

    # Validate configuration
    if not validate_configuration():
        all_valid = False

    print("\n" + "=" * 50)
    if all_valid:
        print("🎉 All checks passed! Configuration is ready.")
        return 0
    else:
        print("❌ Some checks failed. Please fix the issues above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
