"""Podscope: сведения об экземпляре, обработавшем запрос."""

import os
import platform
import socket
import time
from pathlib import Path

from fastapi import FastAPI, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

STATIC = Path(__file__).parent / "static"
STARTED = time.monotonic()
VERSION = os.getenv("APP_VERSION") or "1.0.0"
app = FastAPI(title="Podscope", version=VERSION, docs_url=None, redoc_url=None)
app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.get("/", include_in_schema=False)
async def index():
    return FileResponse(STATIC / "index.html", headers={"Cache-Control": "no-cache"})


@app.get("/healthz")
async def health():
    return {"status": "ok"}


@app.get("/readyz")
async def ready(response: Response):
    if not (STATIC / "index.html").is_file():
        response.status_code = 503
        return {"status": "unavailable"}
    return {"status": "ready"}


@app.get("/api/info")
async def info(response: Response):
    # Каждый запрос должен дойти до сервиса, даже если его URL не изменился.
    response.headers["Cache-Control"] = "no-store"
    pod = os.getenv("POD_NAME")
    if pod or os.getenv("KUBERNETES_SERVICE_HOST"):
        runtime = "Kubernetes"
    elif os.getenv("APP_RUNTIME") == "docker":
        runtime = "Docker"
    else:
        runtime = "Local"

    # В кластере эти четыре поля передаются через Downward API.
    return {
        "version": VERSION,
        "runtime": runtime,
        "instance": pod or socket.gethostname(),
        "pod_name": pod or None,
        "node_name": os.getenv("NODE_NAME") or None,
        "namespace": os.getenv("POD_NAMESPACE") or None,
        "pod_ip": os.getenv("POD_IP") or None,
        "uptime_seconds": int(time.monotonic() - STARTED),
        "python": platform.python_version(),
        "platform": platform.system(),
    }
