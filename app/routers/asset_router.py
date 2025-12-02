"""Router module for asset endpoints."""

from typing import List, Dict

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.controllers.asset_controller import AssetController
from app.core.db import get_db

router = APIRouter(
    prefix="/assets",
    tags=["Assets"],
)

asset_controller = AssetController()


@router.get("/", response_model=List[Dict])
def list_assets(db: Session = Depends(get_db)):
    """
    GET /assets

    Read-only endpoint.

    Returns a list of all assets (tickers) currently registered in the
    database. The response is a list of objects with "id" and "ticker".
    """
    return asset_controller.list_assets(db)
