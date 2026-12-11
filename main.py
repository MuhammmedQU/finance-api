"""Application entry point: creates the app, startup logic and logging middleware."""

import time
from contextlib import asynccontextmanager
from typing import AsyncIterator, Awaitable, Callable

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse

from database import init_db
from routers import records


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Code before `yield` runs at startup, code after it at shutdown."""
    await init_db()  # creates finance.db and the table automatically
    yield
    # Connections are opened/closed per query, so nothing to clean up here.


app = FastAPI(title="Finance API", version="1.0.0", lifespan=lifespan)


@app.middleware("http")
async def log_requests(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Print method, path, status code and duration for every request."""
    start_time = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        # Unexpected crash: log it as 500 and return a clean JSON error.
        response = JSONResponse(
            status_code=500, content={"detail": "Internal server error."}
        )
    duration = time.perf_counter() - start_time
    print(
        f"{request.method} {request.url.path} | "
        f"Status: {response.status_code} | Time: {duration:.4f} seconds"
    )
    return response


app.include_router(records.router)