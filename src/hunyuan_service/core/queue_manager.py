"""Queue manager for handling requests sequentially with proper locking."""

import asyncio
import logging
import time
import uuid
from dataclasses import dataclass
from enum import Enum
from typing import Any

from hunyuan_service.core.model_manager import ModelManager
from hunyuan_service.models.schemas import ImageUnderstandingRequest, TextToImageRequest

logger = logging.getLogger(__name__)


class RequestType(str, Enum):
    """Request type enumeration."""

    TEXT_TO_IMAGE = "text_to_image"
    IMAGE_UNDERSTANDING = "image_understanding"


@dataclass
class QueueItem:
    """Queue item data structure."""

    request_id: str
    request_type: RequestType
    request_data: Any
    future: asyncio.Future
    timestamp: float


class QueueManager:
    """Manages request queue and sequential processing with proper locking."""

    def __init__(self) -> None:
        self.queue: asyncio.Queue = asyncio.Queue()
        self.results: dict[str, Any] = {}
        self.pending_requests: set[str] = set()
        self.queued_requests: set[str] = set()  # 跟踪已入队但未处理的请求
        self.start_time: float = time.time()
        self._processing: bool = False
        self._processor_task: asyncio.Task | None = None
        self._model_lock: asyncio.Lock = asyncio.Lock()
        self.model_manager: ModelManager = ModelManager()

        logger.info("QueueManager initialized with model lock")

    async def start_processing(self) -> None:
        """Start the queue processor."""
        if not self._processing:
            self._processing = True
            # Load models based on service mode
            await self._load_required_models()
            self._processor_task = asyncio.create_task(self._process_queue())
            logger.info("Queue processor started with model lock")

    async def _load_required_models(self) -> None:
        """Load models based on service configuration."""
        from hunyuan_service.config import settings

        logger.info(f"Loading models for service mode: {settings.service_mode}")

        if settings.service_mode == "text_to_image":
            await self.model_manager.load_text_to_image_model()
            logger.info("Text-to-image model loaded successfully")
        elif settings.service_mode == "image_understanding":
            await self.model_manager.load_image_understanding_model()
            logger.info("Image understanding model loaded successfully")
        else:
            logger.warning(f"Unknown service mode: {settings.service_mode}")

    async def stop_processing(self) -> None:
        """Stop the queue processor."""
        logger.info("Stopping queue processor...")
        self._processing = False
        if self._processor_task:
            self._processor_task.cancel()
            try:
                await self._processor_task
            except asyncio.CancelledError:
                pass

        # Unload models to free memory
        await self.model_manager.unload_models()
        logger.info("Queue processor stopped and models unloaded")

    async def _process_queue(self) -> None:
        """Process items from the queue sequentially with model lock."""
        logger.info("Queue processor started")

        while self._processing:
            try:
                # Wait for next item in queue
                item = await asyncio.wait_for(self.queue.get(), timeout=1.0)

                logger.info(
                    f"Processing request {item.request_id} of type {item.request_type}"
                )

                # 从入队跟踪移除，添加到处理中跟踪
                self.queued_requests.discard(item.request_id)
                self.pending_requests.add(item.request_id)

                # Process the item with model lock to ensure single-threaded inference
                async with self._model_lock:
                    logger.info(f"Acquired model lock for request {item.request_id}")
                    result = await self._process_item(item)
                    logger.info(f"Completed processing request {item.request_id}")

                # Store result and resolve future
                self.results[item.request_id] = result
                if not item.future.done():
                    item.future.set_result(result)

                # Remove from pending requests
                self.pending_requests.discard(item.request_id)

                # Mark task as done
                self.queue.task_done()

            except asyncio.TimeoutError:
                # No items in queue, continue
                continue
            except Exception as e:
                # Handle processing error
                logger.error(f"Error processing queue item: {e}")
                if "item" in locals():
                    error_result = {
                        "success": False,
                        "error": f"Processing error: {str(e)}",
                    }
                    self.results[item.request_id] = error_result
                    self.pending_requests.discard(item.request_id)
                    self.queued_requests.discard(item.request_id)  # 也清理入队跟踪
                    if not item.future.done():
                        item.future.set_exception(e)

        logger.info("Queue processor stopped")

    async def _process_item(self, item: QueueItem) -> dict[str, Any]:
        """Process a single queue item."""
        try:
            if item.request_type == RequestType.TEXT_TO_IMAGE:
                return await self._process_text_to_image(item.request_data)
            elif item.request_type == RequestType.IMAGE_UNDERSTANDING:
                return await self._process_image_understanding(item.request_data)
            else:
                logger.error(f"Unknown request type: {item.request_type}")
                return {
                    "success": False,
                    "error": f"Unknown request type: {item.request_type}",
                }
        except Exception as e:
            logger.error(f"Error processing item {item.request_id}: {e}")
            return {"success": False, "error": f"Processing error: {str(e)}"}

    async def _process_text_to_image(
        self, request: TextToImageRequest
    ) -> dict[str, Any]:
        """Process text-to-image request."""
        try:
            result = await self.model_manager.generate_image(
                prompt=request.prompt,
                negative_prompt=request.negative_prompt,
                width=request.width,
                height=request.height,
                num_inference_steps=request.num_inference_steps,
                guidance_scale=request.guidance_scale,
                seed=request.seed,
            )
            return result
        except Exception as e:
            return {
                "success": False,
                "error": f"Text-to-image processing failed: {str(e)}",
            }

    async def _process_image_understanding(
        self, request: ImageUnderstandingRequest
    ) -> dict[str, Any]:
        """Process image understanding request."""
        try:
            result = await self.model_manager.understand_image(
                image_base64=request.image,
                prompt=request.prompt,
                max_tokens=request.max_tokens,
                temperature=request.temperature,
            )
            return result
        except Exception as e:
            return {
                "success": False,
                "error": f"Image understanding processing failed: {str(e)}",
            }

    async def add_text_to_image_request(self, request: TextToImageRequest) -> str:
        """Add text-to-image request to queue."""
        request_id = str(uuid.uuid4())
        future = asyncio.Future()

        item = QueueItem(
            request_id=request_id,
            request_type=RequestType.TEXT_TO_IMAGE,
            request_data=request,
            future=future,
            timestamp=time.time(),
        )

        # 添加到入队跟踪
        self.queued_requests.add(request_id)

        await self.queue.put(item)
        logger.info(f"Added text-to-image request {request_id} to queue")
        return request_id

    async def add_image_understanding_request(
        self, request: ImageUnderstandingRequest
    ) -> str:
        """Add image understanding request to queue."""
        request_id = str(uuid.uuid4())
        future = asyncio.Future()

        item = QueueItem(
            request_id=request_id,
            request_type=RequestType.IMAGE_UNDERSTANDING,
            request_data=request,
            future=future,
            timestamp=time.time(),
        )

        # 添加到入队跟踪
        self.queued_requests.add(request_id)

        await self.queue.put(item)
        logger.info(f"Added image understanding request {request_id} to queue")
        return request_id

    async def get_result(self, request_id: str) -> dict[str, Any]:
        """Get result for a request ID."""
        if request_id in self.results:
            return self.results[request_id]
        elif request_id in self.pending_requests or request_id in self.queued_requests:
            # 请求正在处理中或在队列中等待，等待结果
            max_wait_time = 300  # 5分钟超时
            start_time = time.time()

            while (
                request_id in self.pending_requests
                or request_id in self.queued_requests
            ):
                if time.time() - start_time > max_wait_time:
                    logger.error(f"Request {request_id} timed out")
                    # 清理超时的请求
                    self.pending_requests.discard(request_id)
                    self.queued_requests.discard(request_id)
                    return {"success": False, "error": "Request processing timeout"}
                await asyncio.sleep(0.1)

            # 检查结果是否可用
            if request_id in self.results:
                return self.results[request_id]
            else:
                logger.error(f"Request {request_id} completed but no result found")
                return {
                    "success": False,
                    "error": "Request completed but no result available",
                }
        else:
            # 如果请求不在任何跟踪列表中，返回错误
            logger.warning(f"Request {request_id} not found in any tracking lists")
            return {"success": False, "error": f"Request {request_id} not found"}

    def get_queue_size(self) -> int:
        """Get current queue size."""
        return self.queue.qsize()

    def get_pending_requests_count(self) -> int:
        """Get number of pending requests."""
        return len(self.pending_requests)

    def get_pending_requests(self) -> set[str]:
        """Get set of pending request IDs."""
        return self.pending_requests.copy()

    def clear_queue(self) -> int:
        """Clear the queue and return number of cleared items."""
        cleared_count = 0
        while not self.queue.empty():
            try:
                self.queue.get_nowait()
                self.queue.task_done()
                cleared_count += 1
            except asyncio.QueueEmpty:
                break

        # Clear all tracking sets
        self.pending_requests.clear()
        self.queued_requests.clear()

        logger.info(f"Cleared {cleared_count} items from queue")
        return cleared_count
