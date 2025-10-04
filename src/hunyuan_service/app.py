"""FastAPI application module."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from hunyuan_service.api.http_routes import router as http_router
from hunyuan_service.api.http_routes import set_queue_manager
from hunyuan_service.api.websocket_routes import router as websocket_router
from hunyuan_service.api.websocket_routes import (
    set_queue_manager as set_ws_queue_manager,
)
from hunyuan_service.config import settings
from hunyuan_service.core.queue_manager import QueueManager

# Global queue manager
queue_manager = QueueManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    print("🚀 Starting Hunyuan Service...")
    await queue_manager.start_processing()
    print(f"✅ Service started in {settings.service_mode} mode")

    yield

    # Shutdown
    print("🛑 Shutting down Hunyuan Service...")
    await queue_manager.stop_processing()
    print("✅ Service shutdown complete")


# 创建 FastAPI 应用实例
app = FastAPI(
    title="Hunyuan Service",
    description="AI服务：文生图和图片理解 - 支持HTTP和WebSocket接口",
    version="0.1.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Set the queue manager for HTTP routes
set_queue_manager(queue_manager)

# Set the queue manager for WebSocket routes
set_ws_queue_manager(queue_manager)

# Include routers
app.include_router(http_router, tags=["HTTP API"])
app.include_router(websocket_router, tags=["WebSocket"])


@app.get("/")
async def root():
    """根路径，返回服务信息"""
    return {
        "message": "Hunyuan Service is running",
        "mode": settings.service_mode,
        "docs": "/docs",
        "websocket": "/ws",
        "version": "0.1.0",
    }


@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "healthy",
        "mode": settings.service_mode,
        "queue_size": queue_manager.get_queue_size(),
    }


@app.get("/info")
async def service_info():
    """服务信息端点"""
    return {
        "service": "Hunyuan Service",
        "version": "0.1.0",
        "mode": settings.service_mode,
        "supported_modes": ["text_to_image", "image_understanding"],
        "endpoints": {
            "http": {
                "generate": "/generate",
                "understand": "/understand",
                "status": "/status",
            },
            "websocket": "/ws",
        },
    }
