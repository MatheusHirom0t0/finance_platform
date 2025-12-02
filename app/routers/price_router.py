"""Router module for price endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.controllers.price_controller import PriceController
from app.core.db import get_db

router = APIRouter(
    prefix="/prices",
    tags=["Prices"],
)

price_controller = PriceController()


@router.get("/{ticker}")
def get_prices(ticker: str, db: Session = Depends(get_db)):
    """
    GET /prices/{ticker}

    Read-only endpoint.

    Retrieves prices for the given ticker directly from the database,
    without calling the external provider. If there is no data in the
    database, the controller returns a 404.
    """
    return price_controller.get_prices_from_db(db, ticker)


@router.post("/{ticker}/sync")
def sync_ticker(ticker: str, db: Session = Depends(get_db)):
    """
    POST /prices/{ticker}/sync

    Sync endpoint.

    Calls the external provider (yfinance) to fetch the last 5 days of
    data for the given ticker, persists/updates the records in the
    database and returns the fresh data.

    All error handling (business, DB, domain mapping to HTTP) is delegated
    to the PriceController.
    """
    return price_controller.sync_ticker(db, ticker)
