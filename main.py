"""
Main FastAPI application entrypoint.

This file wires the global FastAPI app, configures CORS, mounts static
files (front-end), and includes the routers.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.routers.price_router import router as price_router
from app.routers.asset_router import router as asset_router


def create_app() -> FastAPI:
    """
    Create and configure the FastAPI application instance.

    :return: Configured FastAPI app.
    """
    app = FastAPI(
        title="Stock Price Collector and Viewer (NASDAQ)",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.mount("/static", StaticFiles(directory="static"), name="static")

    app.include_router(price_router)
    app.include_router(asset_router)

    return app


app = create_app()
