"""Price Repository"""

from typing import List, Optional, Dict

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.core.db import Price
from app.core.exceptions import RepositoryError


class PriceRepository:
    """
    Repository responsible for CRUD operations on Price entities.
    """

    def _commit(self, db: Session) -> None:
        """
        Commit the current database transaction.

        Rolls back and raises RepositoryError if the operation fails.
        """
        try:
            db.commit()
        except SQLAlchemyError as exc:
            db.rollback()
            raise RepositoryError("Failed to commit database transaction.") from exc

    def create_price_record(self, db: Session, asset_id: int, record: Dict) -> Price:
        """
        Create a new Price entry in the database.

        :param db: SQLAlchemy Session.
        :param asset_id: ID of the related asset.
        :param record: Dictionary containing financial values.
        :return: Price object (not yet committed).
        """
        try:
            obj = Price(
                asset_id=asset_id,
                date=record.get("Date"),
                open=record.get("Open"),
                high=record.get("High"),
                low=record.get("Low"),
                close=record.get("Close"),
                volume=record.get("Volume"),
            )
            db.add(obj)
            return obj
        except SQLAlchemyError as exc:
            raise RepositoryError("Failed to create price record.") from exc

    def get_price_by_asset_and_date(
        self,
        db: Session,
        asset_id: int,
        date: str,
    ) -> Optional[Price]:
        """
        Retrieve a price record for a given asset on a specific date.

        :param db: SQLAlchemy Session.
        :param asset_id: ID of the asset.
        :param date: Date string to search for.
        :return: Price object or None.
        """
        try:
            return (
                db.query(Price)
                .filter(Price.asset_id == asset_id, Price.date == date)
                .first()
            )
        except SQLAlchemyError as exc:
            raise RepositoryError("Failed to query price by asset and date.") from exc

    def update_price_record(self, db: Session, price: Price, record: Dict) -> Price:
        """
        Update an existing Price record with new financial values.

        :param db: SQLAlchemy Session.
        :param price: Price instance to update.
        :param record: Dictionary containing updated values.
        :return: Updated Price instance (not committed).
        """
        try:
            price.open = record.get("Open")
            price.high = record.get("High")
            price.low = record.get("Low")
            price.close = record.get("Close")
            price.volume = record.get("Volume")
            return price
        except SQLAlchemyError as exc:
            raise RepositoryError("Failed to update price record.") from exc

    def get_prices_by_asset_id(self, db: Session, asset_id: int) -> List[Price]:
        """
        Retrieve all Price records associated with a specific asset.

        Results are ordered by date (ascending).

        :param db: SQLAlchemy Session.
        :param asset_id: ID of the asset.
        :return: List of Price objects.
        """
        try:
            return (
                db.query(Price)
                .filter(Price.asset_id == asset_id)
                .order_by(Price.date.asc())
                .all()
            )
        except SQLAlchemyError as exc:
            raise RepositoryError("Failed to query prices by asset id.") from exc

    def commit(self, db: Session) -> None:
        """
        Public method to commit changes to the database.

        Thin wrapper around _commit().
        """
        self._commit(db)
