"""WebSocket routes for real-time communication."""

import asyncio
import json
import uuid

from fastapi import Depends, WebSocket, WebSocketDisconnect
from fastapi.routing import APIRouter

from hunyuan_service.api.dependencies import get_service_mode
from hunyuan_service.core.queue_manager import QueueManager
from hunyuan_service.models.schemas import (
    ImageUnderstandingRequest,
    ServiceMode,
    TextToImageRequest,
)

# Create router
router = APIRouter()

# Store active WebSocket connections
active_connections: dict[str, WebSocket] = {}


class ConnectionManager:
    """Manage WebSocket connections."""

    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        """Accept a WebSocket connection."""
        await websocket.accept()
        self.active_connections[client_id] = websocket

    def disconnect(self, client_id: str):
        """Remove a WebSocket connection."""
        if client_id in self.active_connections:
            del self.active_connections[client_id]

    async def send_personal_message(self, message: dict, client_id: str):
        """Send message to a specific client."""
        if client_id in self.active_connections:
            try:
                await self.active_connections[client_id].send_text(json.dumps(message))
            except Exception:
                # Connection might be closed, remove it
                self.disconnect(client_id)

    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients."""
        disconnected = []
        for client_id, connection in self.active_connections.items():
            try:
                await connection.send_text(json.dumps(message))
            except Exception:
                disconnected.append(client_id)

        # Clean up disconnected connections
        for client_id in disconnected:
            self.disconnect(client_id)


# Global connection manager
manager = ConnectionManager()

# Global queue manager (will be injected from main app)
queue_manager: QueueManager = None


def set_queue_manager(manager: QueueManager) -> None:
    """Set the queue manager instance."""
    global queue_manager
    queue_manager = manager


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    current_mode: ServiceMode = Depends(get_service_mode),  # noqa: B008
):
    """WebSocket endpoint for real-time communication."""
    client_id = str(uuid.uuid4())

    try:
        await manager.connect(websocket, client_id)

        # Send welcome message
        await manager.send_personal_message(
            {
                "type": "connection",
                "data": {
                    "client_id": client_id,
                    "service_mode": current_mode.value,
                    "message": "Connected to Hunyuan Service",
                },
            },
            client_id,
        )

        while True:
            # Receive message from client
            data = await websocket.receive_text()

            try:
                message = json.loads(data)
                await handle_websocket_message(
                    websocket, message, client_id, current_mode
                )
            except json.JSONDecodeError:
                await manager.send_personal_message(
                    {"type": "error", "data": {"message": "Invalid JSON format"}},
                    client_id,
                )
            except Exception as e:
                await manager.send_personal_message(
                    {
                        "type": "error",
                        "data": {"message": f"Error processing message: {str(e)}"},
                    },
                    client_id,
                )

    except WebSocketDisconnect:
        manager.disconnect(client_id)
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(client_id)


async def handle_websocket_message(
    websocket: WebSocket, message: dict, client_id: str, current_mode: ServiceMode
):
    """Handle incoming WebSocket message."""
    message_type = message.get("type")
    data = message.get("data", {})

    if message_type == "ping":
        # Respond to ping
        await manager.send_personal_message(
            {"type": "pong", "data": {"timestamp": asyncio.get_event_loop().time()}},
            client_id,
        )

    elif message_type == "generate":
        # Handle text-to-image generation
        if current_mode != ServiceMode.TEXT_TO_IMAGE:
            await manager.send_personal_message(
                {
                    "type": "error",
                    "data": {
                        "message": f"Service is in {current_mode.value} mode, text-to-image not available"
                    },
                },
                client_id,
            )
            return

        try:
            request = TextToImageRequest(**data)
            await handle_text_to_image_websocket(websocket, request, client_id)
        except Exception as e:
            await manager.send_personal_message(
                {"type": "error", "data": {"message": f"Invalid request: {str(e)}"}},
                client_id,
            )

    elif message_type == "understand":
        # Handle image understanding
        if current_mode != ServiceMode.IMAGE_UNDERSTANDING:
            await manager.send_personal_message(
                {
                    "type": "error",
                    "data": {
                        "message": f"Service is in {current_mode.value} mode, image understanding not available"
                    },
                },
                client_id,
            )
            return

        try:
            request = ImageUnderstandingRequest(**data)
            await handle_image_understanding_websocket(websocket, request, client_id)
        except Exception as e:
            await manager.send_personal_message(
                {"type": "error", "data": {"message": f"Invalid request: {str(e)}"}},
                client_id,
            )

    else:
        await manager.send_personal_message(
            {
                "type": "error",
                "data": {"message": f"Unknown message type: {message_type}"},
            },
            client_id,
        )


async def handle_text_to_image_websocket(
    websocket: WebSocket, request: TextToImageRequest, client_id: str
):
    """Handle text-to-image generation via WebSocket."""
    request_id = str(uuid.uuid4())

    # Send generation started message
    await manager.send_personal_message(
        {
            "type": "generation_started",
            "data": {"request_id": request_id, "prompt": request.prompt},
        },
        client_id,
    )

    try:
        # Check if queue manager is available
        if queue_manager is None:
            await manager.send_personal_message(
                {
                    "type": "generation_failed",
                    "data": {
                        "request_id": request_id,
                        "error": "Queue manager not available",
                    },
                },
                client_id,
            )
            return

        # Add request to queue
        request_id = await queue_manager.add_text_to_image_request(request)

        # Wait for result
        result = await asyncio.wait_for(
            queue_manager.get_result(request_id), timeout=300.0
        )

        if result.get("success"):
            await manager.send_personal_message(
                {
                    "type": "generation_complete",
                    "data": {
                        "request_id": request_id,
                        "success": True,
                        "image": result.get("image"),
                        "metadata": result.get("metadata"),
                    },
                },
                client_id,
            )
        else:
            await manager.send_personal_message(
                {
                    "type": "generation_failed",
                    "data": {"request_id": request_id, "error": result.get("error")},
                },
                client_id,
            )

    except asyncio.TimeoutError:
        await manager.send_personal_message(
            {
                "type": "generation_failed",
                "data": {"request_id": request_id, "error": "Generation timeout"},
            },
            client_id,
        )
    except Exception as e:
        await manager.send_personal_message(
            {
                "type": "generation_failed",
                "data": {
                    "request_id": request_id,
                    "error": f"Generation error: {str(e)}",
                },
            },
            client_id,
        )


async def handle_image_understanding_websocket(
    websocket: WebSocket, request: ImageUnderstandingRequest, client_id: str
):
    """Handle image understanding via WebSocket."""
    request_id = str(uuid.uuid4())

    # Send understanding started message
    await manager.send_personal_message(
        {
            "type": "understanding_started",
            "data": {"request_id": request_id, "prompt": request.prompt},
        },
        client_id,
    )

    try:
        # Check if queue manager is available
        if queue_manager is None:
            await manager.send_personal_message(
                {
                    "type": "understanding_failed",
                    "data": {
                        "request_id": request_id,
                        "error": "Queue manager not available",
                    },
                },
                client_id,
            )
            return

        # Add request to queue
        request_id = await queue_manager.add_image_understanding_request(request)

        # Wait for result
        result = await asyncio.wait_for(
            queue_manager.get_result(request_id), timeout=300.0
        )

        if result.get("success"):
            await manager.send_personal_message(
                {
                    "type": "understanding_complete",
                    "data": {
                        "request_id": request_id,
                        "success": True,
                        "text": result.get("text"),
                        "metadata": result.get("metadata"),
                    },
                },
                client_id,
            )
        else:
            await manager.send_personal_message(
                {
                    "type": "understanding_failed",
                    "data": {"request_id": request_id, "error": result.get("error")},
                },
                client_id,
            )

    except asyncio.TimeoutError:
        await manager.send_personal_message(
            {
                "type": "understanding_failed",
                "data": {"request_id": request_id, "error": "Understanding timeout"},
            },
            client_id,
        )
    except Exception as e:
        await manager.send_personal_message(
            {
                "type": "understanding_failed",
                "data": {
                    "request_id": request_id,
                    "error": f"Understanding error: {str(e)}",
                },
            },
            client_id,
        )
