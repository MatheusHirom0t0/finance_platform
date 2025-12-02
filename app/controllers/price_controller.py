"""Controller module for prices."""

from typing import Dict

from sqlalchemy.orm import Session

from app.services.price_service import PriceService
from app.core.exceptions import (
    ServiceError,
    RepositoryError,
    TickerNotFoundError,
    InvalidTickerError,
    NoDataForTickerError,
    to_http_exception,
)


class PriceController:
    """
    Controller for price-related operations.
    Responsible for:
    - Receiving raw route params,
    - Delegating work to the PriceService,
    - Converting domain exceptions to HTTP errors,
    - Shaping consistent API response payloads.
    """

    def __init__(self):
        self.service = PriceService()

    def sync_ticker(self, db: Session, raw_ticker: str) -> Dict:
        """
        Sync a ticker with external provider and persist into DB.

        :param db: SQLAlchemy Session.
        :param raw_ticker: Ticker from router.
        :return: { "ticker": ..., "data": [...] }
        """
        normalized_for_payload = raw_ticker.upper()

        try:
            data = self.service.sync_ticker_from_yfinance(db, raw_ticker)
            return {"ticker": normalized_for_payload, "data": data}

        except (
            InvalidTickerError,
            TickerNotFoundError,
            ServiceError,
            RepositoryError,
        ) as exc:
            raise to_http_exception(
                exc,
                ticker=normalized_for_payload,
                context="sync",
            ) from exc

    def get_prices_from_db(self, db: Session, raw_ticker: str) -> Dict:
        """
        Retrieve persisted prices only from the database.

        :param db: SQLAlchemy Session.
        :param raw_ticker: Ticker from router.
        :return: { "ticker": ..., "data": [...] }
        """
        normalized_for_payload = raw_ticker.upper()

        try:
            data = self.service.get_prices_from_db(db, raw_ticker)

            if not data:
                raise NoDataForTickerError(
                    f"No price data stored in the database for ticker '{normalized_for_payload}'."
                )

            return {"ticker": normalized_for_payload, "data": data}

        except (
            InvalidTickerError,
            NoDataForTickerError,
            ServiceError,
            RepositoryError,
        ) as exc:
            raise to_http_exception(
                exc,
                ticker=normalized_for_payload,
                context="read",
            ) from exc
