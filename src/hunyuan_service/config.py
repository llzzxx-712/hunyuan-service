"""Configuration module for the service."""

import os
from pathlib import Path
from typing import Literal

# 修复：从 pydantic-settings 导入 BaseSettings
try:
    from pydantic_settings import BaseSettings
except ImportError:
    # 回退方案，兼容旧版本
    from pydantic import BaseSettings


class Settings(BaseSettings):
    """Application settings with comprehensive configuration."""

    # Service configuration
    service_mode: Literal["text_to_image", "image_understanding"] = "text_to_image"
    host: str = "0.0.0.0"
    port: int = 8000

    # Model configuration
    cache_dir: str = "./models"
    hunyuan_model_name: str = "Tencent-Hunyuan/HunyuanDiT-1.5B"
    qwen_model_name: str = "Qwen/Qwen2.5-VL-3B"

    # HuggingFace configuration
    hf_token: str | None = None
    hf_home: str | None = None
    transformers_cache: str | None = None

    # Model-specific configuration
    max_queue_size: int = 100
    request_timeout: int = 300  # 5 minutes
    model_timeout: int = 600  # 10 minutes

    # Development configuration
    debug: bool = False
    log_level: str = "INFO"

    # Offline configuration
    offline_mode: bool = False
    use_placeholder_models: bool = False
    disable_model_download: bool = False

    # Performance configuration
    max_memory_usage: float = 0.8  # 80% of available memory
    enable_model_optimization: bool = True

    # Docker configuration
    docker_mode: bool = False
    volume_mount_path: str | None = None

    class Config:
        """Pydantic config."""

        env_file = ".env"
        extra = "ignore"  # 忽略额外的环境变量
        case_sensitive = False  # 允许大小写不敏感的环境变量

    def __init__(self, **kwargs):
        """Initialize settings with environment variable setup."""
        super().__init__(**kwargs)
        self._setup_huggingface_environment()

    def _setup_huggingface_environment(self) -> None:
        """Setup HuggingFace environment variables."""
        if self.hf_token:
            os.environ["HF_TOKEN"] = self.hf_token

        if self.hf_home:
            os.environ["HF_HOME"] = self.hf_home
        elif not os.environ.get("HF_HOME"):
            # Set default HF_HOME to cache_dir
            os.environ["HF_HOME"] = str(Path(self.cache_dir).absolute())

        if self.transformers_cache:
            os.environ["TRANSFORMERS_CACHE"] = self.transformers_cache
        elif not os.environ.get("TRANSFORMERS_CACHE"):
            # Set default TRANSFORMERS_CACHE to cache_dir
            os.environ["TRANSFORMERS_CACHE"] = str(Path(self.cache_dir).absolute())

        # 确保缓存目录存在
        try:
            Path(self.cache_dir).mkdir(parents=True, exist_ok=True)
        except PermissionError:
            # 如果无法创建目录，使用临时目录
            import tempfile

            temp_dir = tempfile.mkdtemp(prefix="hunyuan_models_")
            self.cache_dir = temp_dir
            os.environ["HF_HOME"] = temp_dir
            os.environ["TRANSFORMERS_CACHE"] = temp_dir

    @property
    def cache_path(self) -> Path:
        """Get cache directory as Path object."""
        return Path(self.cache_dir).absolute()

    @property
    def is_docker_mode(self) -> bool:
        """Check if running in Docker mode."""
        return self.docker_mode or os.path.exists("/.dockerenv")

    def get_model_cache_path(self, model_name: str) -> Path:
        """Get model-specific cache path."""
        return self.cache_path / model_name.replace("/", "--")

    def validate_configuration(self) -> bool:
        """Validate configuration settings."""
        try:
            # Check if cache directory is writable
            self.cache_path.mkdir(parents=True, exist_ok=True)

            # Check if port is valid
            if not (1 <= self.port <= 65535):
                raise ValueError(f"Invalid port: {self.port}")

            # Check if service mode is valid
            if self.service_mode not in ["text_to_image", "image_understanding"]:
                raise ValueError(f"Invalid service mode: {self.service_mode}")

            return True
        except Exception as e:
            print(f"Configuration validation failed: {e}")
            return False


settings = Settings()
