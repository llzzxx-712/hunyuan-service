"""HTTP routes for the service."""

import asyncio
import time
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from hunyuan_service.api.dependencies import (
    get_image_understanding_mode,
    get_service_mode,
    get_text_to_image_mode,
)
from hunyuan_service.core.queue_manager import QueueManager
from hunyuan_service.models.schemas import (
    ImageUnderstandingRequest,
    ImageUnderstandingResponse,
    ServiceMode,
    StatusResponse,
    TextToImageRequest,
    TextToImageResponse,
)

# Create router
router = APIRouter()

# Global queue manager (will be initialized in main app)
queue_manager: QueueManager = None


def set_queue_manager(manager: QueueManager) -> None:
    """Set the queue manager instance."""
    global queue_manager
    queue_manager = manager


@router.get("/", response_model=dict)
async def root():
    """Root endpoint with service information."""
    return {
        "message": "Hunyuan Service API",
        "version": "0.1.0",
        "docs": "/docs",
        "websocket": "/ws",
    }


@router.get("/health", response_model=dict)
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": time.time()}


@router.get("/status", response_model=StatusResponse)
async def get_status(current_mode: Annotated[ServiceMode, Depends(get_service_mode)]):
    """Get service status and queue information."""
    if queue_manager is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Queue manager not initialized",
        )

    return StatusResponse(
        status="running",
        mode=current_mode,
        queue_size=queue_manager.get_queue_size(),
        uptime=time.time() - queue_manager.start_time,
    )


@router.get("/queue/pending")
async def get_pending_requests():
    """Get pending requests information."""
    if queue_manager is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Queue manager not initialized",
        )

    return {
        "pending_count": queue_manager.get_pending_requests_count(),
        "pending_requests": list(queue_manager.get_pending_requests()),
        "queue_size": queue_manager.get_queue_size(),
    }


@router.post("/generate", response_model=TextToImageResponse)
async def generate_image(
    request: TextToImageRequest,
    _: Annotated[ServiceMode, Depends(get_text_to_image_mode)],
):
    """Generate image from text prompt."""
    if queue_manager is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Queue manager not initialized",
        )

    try:
        # Add request to queue
        request_id = await queue_manager.add_text_to_image_request(request)

        # Wait for result (with timeout)
        result = await asyncio.wait_for(
            queue_manager.get_result(request_id),
            timeout=300.0,  # 5 minutes timeout
        )

        return TextToImageResponse(
            success=result.get("success", False),
            image=result.get("image"),
            metadata=result.get("metadata"),
            error=result.get("error"),
        )

    except asyncio.TimeoutError:
        return TextToImageResponse(
            success=False, error="Request timeout - generation took too long"
        )
    except Exception as e:
        return TextToImageResponse(
            success=False, error=f"Internal server error: {str(e)}"
        )


@router.post("/understand", response_model=ImageUnderstandingResponse)
async def understand_image(
    request: ImageUnderstandingRequest,
    _: Annotated[ServiceMode, Depends(get_image_understanding_mode)],
):
    """Understand image with text prompt."""
    if queue_manager is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Queue manager not initialized",
        )

    try:
        # Add request to queue
        request_id = await queue_manager.add_image_understanding_request(request)

        # Wait for result (with timeout)
        result = await asyncio.wait_for(
            queue_manager.get_result(request_id),
            timeout=300.0,  # 5 minutes timeout
        )

        return ImageUnderstandingResponse(
            success=result.get("success", False),
            text=result.get("text"),
            metadata=result.get("metadata"),
            error=result.get("error"),
        )

    except asyncio.TimeoutError:
        return ImageUnderstandingResponse(
            success=False, error="Request timeout - understanding took too long"
        )
    except Exception as e:
        return ImageUnderstandingResponse(
            success=False, error=f"Internal server error: {str(e)}"
        )


@router.get("/queue/size")
async def get_queue_size():
    """Get current queue size."""
    if queue_manager is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Queue manager not initialized",
        )

    return {"queue_size": queue_manager.get_queue_size()}


@router.delete("/queue/clear")
async def clear_queue():
    """Clear the request queue."""
    if queue_manager is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Queue manager not initialized",
        )

    cleared_count = queue_manager.clear_queue()
    return {"message": f"Cleared {cleared_count} requests from queue"}


@router.get("/models/info")
async def get_model_info():
    """Get information about loaded models."""
    if queue_manager is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Queue manager not initialized",
        )

    model_info = queue_manager.model_manager.get_model_info()
    return model_info
