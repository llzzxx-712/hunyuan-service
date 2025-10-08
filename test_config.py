from src.hunyuan_service.config import settings

print(f"Service mode: {settings.service_mode}")
print(f"Debug: {settings.debug}")
print(f"Cache dir: {settings.cache_dir}")
print(f"HF_HOME env: {settings.hf_home}")
