import asyncio
import os
from typing import Callable, Tuple

from fastapi import FastAPI
from fastapi.responses import JSONResponse
import uvicorn


def create_health_app(is_ready: Callable[[], bool]) -> FastAPI:
    app = FastAPI()

    @app.get("/health")
    async def health() -> dict:
        return {"status": "ok"}

    @app.get("/ready")
    async def ready() -> dict:
        if is_ready():
            return {"status": "ready"}
        return JSONResponse({"status": "not_ready"}, status_code=503)

    return app


async def start_health_server(
    is_ready: Callable[[], bool],
    host: str | None = None,
    port: int | None = None,
) -> Tuple[uvicorn.Server, asyncio.Task]:
    resolved_host = host or os.getenv("HEALTH_HOST", "0.0.0.0")
    resolved_port = port or int(os.getenv("HEALTH_PORT", "8000"))

    app = create_health_app(is_ready)
    config = uvicorn.Config(app=app, host=resolved_host, port=resolved_port, log_level="info")
    server = uvicorn.Server(config=config)
    task = asyncio.create_task(server.serve())
    return server, task
