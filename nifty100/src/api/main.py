"""Local REST API for the Nifty 100 Financial Intelligence Platform."""

import logging
from contextlib import asynccontextmanager
from time import perf_counter

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.data import universe
from src.api.routers import (
    companies,
    documents,
    health,
    peers,
    portfolio,
    screener,
    sectors,
    valuation,
)

logger = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(app):
    """Warm the read-only screener snapshot before accepting requests."""
    app.state.started_at = perf_counter()
    universe()
    yield


app = FastAPI(
    title="Nifty 100 Analytics API",
    version="1.0.0",
    lifespan=lifespan,
    description="Read-only financial history. Stock prices and market valuation inputs are simulated.",
)
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["GET"], allow_headers=["*"]
)


@app.middleware("http")
async def request_log(request, call_next):
    """Log method, request path and elapsed milliseconds."""
    start = perf_counter()
    try:
        return await call_next(request)
    finally:
        logger.info(
            "%s %s %.1f ms",
            request.method,
            request.url.path,
            1000 * (perf_counter() - start),
        )


for module in (
    companies,
    screener,
    sectors,
    peers,
    valuation,
    portfolio,
    documents,
    health,
):
    app.include_router(module.router, prefix="/api/v1")
