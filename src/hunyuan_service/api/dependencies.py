"""FastAPI dependencies for dependency injection."""

from typing import Annotated

from fastapi import Depends, HTTPException, status

from hunyuan_service.config import settings
from hunyuan_service.models.schemas import ServiceMode


def get_service_mode() -> ServiceMode:
    """Get current service mode."""
    return ServiceMode(settings.service_mode)


def validate_service_mode(
    required_mode: ServiceMode,
    current_mode: Annotated[ServiceMode, Depends(get_service_mode)],
) -> ServiceMode:
    """Validate that the service is in the required mode."""
    if current_mode != required_mode:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Service is in {current_mode.value} mode, but {required_mode.value} is required",
        )
    return current_mode


def get_text_to_image_mode(
    current_mode: Annotated[ServiceMode, Depends(get_service_mode)],
) -> ServiceMode:
    """Validate service is in text-to-image mode."""
    return validate_service_mode(ServiceMode.TEXT_TO_IMAGE, current_mode)


def get_image_understanding_mode(
    current_mode: Annotated[ServiceMode, Depends(get_service_mode)],
) -> ServiceMode:
    """Validate service is in image understanding mode."""
    return validate_service_mode(ServiceMode.IMAGE_UNDERSTANDING, current_mode)
