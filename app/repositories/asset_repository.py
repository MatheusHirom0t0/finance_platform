"""Asset repository"""

from typing import List, Optional

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.db import Asset
from app.core.exceptions import RepositoryError


class AssetRepository:
    """Repository for Asset entities."""

    def _commit(self, db: Session) -> None:
        """
        Commit the current database transaction.

        If the commit fails due to a SQLAlchemy error, the transaction
        is rolled back and a RepositoryError is raised.

        :param db: SQLAlchemy Session.
        :raises RepositoryError: If commit fails.
        """
        try:
            db.commit()
        except SQLAlchemyError as exc:
            db.rollback()
            raise RepositoryError("Failed to commit database transaction.") from exc

    def get_all_assets(self, db: Session) -> List[Asset]:
        """
        Retrieve all asset records from the database, ordered alphabetically
        by ticker symbol.

        :param db: SQLAlchemy Session.
        :return: List of Asset models.
        :raises RepositoryError: If the query operation fails.
        """
        try:
            return db.query(Asset).order_by(Asset.ticker.asc()).all()
        except SQLAlchemyError as exc:
            raise RepositoryError("Failed to query all assets.") from exc

    def get_asset_by_ticker(self, db: Session, ticker: str) -> Optional[Asset]:
        """
        Retrieve a single Asset by its ticker symbol.

        Ticker comparison is case-insensitive; the repository normalizes
        it to uppercase before querying.

        :param db: SQLAlchemy Session.
        :param ticker: Ticker symbol to search for.
        :return: Asset instance or None if not found.
        :raises RepositoryError: If the query operation fails.
        """
        try:
            return db.query(Asset).filter(Asset.ticker == ticker.upper()).first()
        except SQLAlchemyError as exc:
            raise RepositoryError("Failed to query asset by ticker.") from exc

    def create_asset(self, db: Session, ticker: str) -> Asset:
        """
        Create and persist a new Asset record in the database.

        The ticker is normalized to uppercase before insertion.
        A commit is executed automatically, followed by a refresh
        to load the generated primary key.

        :param db: SQLAlchemy Session.
        :param ticker: Ticker symbol for the new asset.
        :return: Newly created Asset instance.
        :raises RepositoryError: If the insert or commit fails.
        """
        try:
            asset = Asset(ticker=ticker.upper())
            db.add(asset)
            self._commit(db)
            db.refresh(asset)
            return asset
        except SQLAlchemyError as exc:
            raise RepositoryError("Failed to create asset.") from exc

    def get_or_create_asset(self, db: Session, ticker: str) -> Asset:
        """
        Retrieve an Asset by ticker. If it does not exist, create a new one.

        Useful for ensuring that a given ticker has a corresponding
        Asset row before inserting related Price records.

        :param db: SQLAlchemy Session.
        :param ticker: Ticker symbol.
        :return: Existing or newly created Asset instance.
        """
        asset = self.get_asset_by_ticker(db, ticker)
        if asset is None:
            asset = self.create_asset(db, ticker)
        return asset
