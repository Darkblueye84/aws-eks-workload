from __future__ import annotations

import logging
import signal
import sys
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, PlainTextResponse

from app.config import Settings

STARTED = time.time()
settings = Settings.from_env()

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger("aws-eks-workload")
_shutdown = False


def request_shutdown() -> None:
    global _shutdown
    _shutdown = True
    logger.info("shutdown signal received")


@asynccontextmanager
async def lifespan(app: FastAPI):
    signal.signal(signal.SIGTERM, lambda *_: request_shutdown())
    signal.signal(signal.SIGINT, lambda *_: request_shutdown())
    logger.info("starting app env=%s port=%s", settings.app_env, settings.port)
    yield
    logger.info("application stopped")


app = FastAPI(title="aws-eks-workload", lifespan=lifespan)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    ms = (time.perf_counter() - start) * 1000
    logger.info(
        "%s %s %s %.1fms",
        request.method,
        request.url.path,
        response.status_code,
        ms,
    )
    return response


@app.get("/health")
def health():
    return {"status": "ok", "env": settings.app_env}


@app.get("/ready")
def ready():
    if not settings.ready or _shutdown:
        return JSONResponse(
            status_code=503,
            content={"status": "not_ready", "shutting_down": _shutdown},
        )
    return {"status": "ready"}


@app.get("/metrics")
def metrics():
    return {
        "uptime_sec": round(time.time() - STARTED, 2),
        "env": settings.app_env,
        "region": settings.aws_region,
        "shutting_down": _shutdown,
    }


@app.get("/")
def root():
    return PlainTextResponse("aws-eks-workload\n")


def run() -> None:
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=settings.port,
        log_level=settings.log_level.lower(),
    )


if __name__ == "__main__":
    run()