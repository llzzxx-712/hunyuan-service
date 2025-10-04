"""Main entry point for the service."""

import uvicorn

from hunyuan_service.config import settings


def main() -> None:
    """Start the FastAPI server."""
    import sys

    # 检查命令行参数中的端口
    port = settings.port
    if len(sys.argv) > 1:
        for arg in sys.argv[1:]:
            if arg.startswith("--port="):
                port = int(arg.split("=")[1])
            elif arg.startswith("-p"):
                port = int(sys.argv[sys.argv.index(arg) + 1])

    uvicorn.run(
        "hunyuan_service.app:app",  # 确保这里指向 app.py 中的 app
        host=settings.host,
        port=port,
        reload=True,  # 开发模式下自动重载
    )


if __name__ == "__main__":
    main()
