"""Service module for price-related business logic."""

from typing import List, Dict

import logging

import pandas as pd
import yfinance as yf
from sqlalchemy.orm import Session

from app.repositories.price_repository import PriceRepository
from app.repositories.asset_repository import AssetRepository
from app.core.exceptions import (
    ServiceError,
    TickerNotFoundError,
    InvalidTickerError,
)

logger = logging.getLogger(__name__)


class PriceService:
    """
    Service layer responsible for business logic related to price data.

    This class handles:
    - Fetching price data from yfinance,
    - Normalizing raw DataFrames,
    - Coordinating persistence via repository layers,
    - Transforming operational errors into service-level exceptions.
    """

    def __init__(self) -> None:
        """Initialize service with repositories."""
        self.price_repo = PriceRepository()
        self.asset_repo = AssetRepository()

    def _normalize_and_validate_ticker(self, ticker: str) -> str:
        """
        Normalize and validate a raw ticker string.

        :param ticker: Raw stock ticker symbol.
        :return: Normalized ticker.
        :raises InvalidTickerError: If ticker is empty or has invalid format.
        """
        normalized = (ticker or "").strip().upper()

        if not normalized:
            raise InvalidTickerError("Ticker cannot be empty.")

        if not normalized.replace(".", "").isalnum():
            raise InvalidTickerError(f"Invalid ticker format: '{normalized}'.")

        return normalized

    def fetch_last_5_days_raw(self, ticker: str) -> pd.DataFrame:
        """
        Fetch the last 5 days of raw price data from yfinance.

        :param ticker: Stock ticker symbol (will be normalized/validated).
        :return: Raw Pandas DataFrame.
        :raises InvalidTickerError: If ticker is invalid.
        :raises TickerNotFoundError: If no data is returned.
        :raises ServiceError: If the external provider fails.
        """
        normalized_ticker = self._normalize_and_validate_ticker(ticker)

        try:
            df = yf.download(
                normalized_ticker,
                period="90d",
                auto_adjust=False,
                progress=False,
            )
        except Exception as exc:
            msg = str(exc)
            logger.error(
                "Failed to fetch data from yfinance for ticker '%s': %s",
                normalized_ticker,
                msg,
            )

            if (
                "No data found" in msg
                or "possibly delisted" in msg
                or "Quote not found" in msg
            ):
                raise TickerNotFoundError(
                    f"No data found for ticker '{normalized_ticker}'. "
                    "It may not exist or may be delisted."
                ) from exc

            raise ServiceError(
                f"Failed to fetch data from yfinance for ticker '{normalized_ticker}'."
            ) from exc

        if df.empty:
            raise TickerNotFoundError(
                f"No data returned for ticker '{normalized_ticker}'."
            )

        return df

    def normalize_prices_df(self, df: pd.DataFrame) -> List[Dict]:
        """
        Convert a raw yfinance DataFrame into a JSON-friendly list of dicts.

        :param df: Raw DataFrame.
        :return: List of cleaned rows.
        :raises ServiceError: If normalization fails.
        """
        try:
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)

            df = df.reset_index()
            df["Date"] = pd.to_datetime(df["Date"]).dt.strftime("%Y-%m-%d")

            cols = ["Date", "Open", "High", "Low", "Close", "Volume"]
            df = df[cols]

            records = df.to_dict(orient="records")
            return [{str(k): v for k, v in rec.items()} for rec in records]

        except Exception as exc:
            logger.error("Failed to normalize price data: %s", exc)
            raise ServiceError("Failed to normalize price data.") from exc

    def get_last_5_days(self, ticker: str) -> List[Dict]:
        """
        High-level helper to fetch + normalize yfinance data.

        :param ticker: Stock ticker symbol.
        :return: Cleaned list of price records.
        :raises InvalidTickerError, TickerNotFoundError, ServiceError
        """
        df = self.fetch_last_5_days_raw(ticker)
        return self.normalize_prices_df(df)

    def sync_ticker_from_yfinance(self, db: Session, ticker: str) -> List[Dict]:
        """
        Synchronize last 5 days of price data into the database.

        Steps:
        - Normalize/validate ticker,
        - Fetch data from yfinance,
        - Ensure its Asset exists,
        - Insert/update Price rows,
        - Commit once at the end.

        :param db: SQLAlchemy Session.
        :param ticker: Stock ticker symbol.
        :return: List of normalized price records.
        :raises InvalidTickerError, TickerNotFoundError, ServiceError
        """
        normalized_ticker = self._normalize_and_validate_ticker(ticker)

        records = self.get_last_5_days(normalized_ticker)

        asset = self.asset_repo.get_or_create_asset(db, normalized_ticker)

        for rec in records:
            date = rec.get("Date")
            if not date:
                continue

            existing = self.price_repo.get_price_by_asset_and_date(db, asset.id, date)

            if existing is None:
                self.price_repo.create_price_record(db, asset.id, rec)
            else:
                self.price_repo.update_price_record(db, existing, rec)

        self.price_repo.commit(db)

        return records

    def get_prices_from_db(self, db: Session, ticker: str) -> List[Dict]:
        """
        Return already persisted price data for a given ticker.

        :param db: SQLAlchemy Session.
        :param ticker: Stock ticker symbol.
        :return: List of dict rows. Empty list if asset not found.
        :raises InvalidTickerError: If ticker is invalid.
        """
        normalized_ticker = self._normalize_and_validate_ticker(ticker)

        asset = self.asset_repo.get_asset_by_ticker(db, normalized_ticker)
        if asset is None:
            return []

        prices = self.price_repo.get_prices_by_asset_id(db, asset.id)

        return [
            {
                "Date": p.date,
                "Open": p.open,
                "High": p.high,
                "Low": p.low,
                "Close": p.close,
                "Volume": p.volume,
            }
            for p in prices
        ]
