"""Service module for asset-related business logic."""

from typing import List, Dict

from sqlalchemy.orm import Session

from app.repositories.asset_repository import AssetRepository
from app.core.exceptions import ServiceError, RepositoryError


class AssetService:
    """
    Service layer for assets.

    This class encapsulates business rules for listing and managing
    assets, delegating all persistence operations to AssetRepository.
    """

    def __init__(self) -> None:
        """
        Initialize AssetService with its underlying repository instance.
        """
        self.repository = AssetRepository()

    def list_assets(self, db: Session) -> List[Dict]:
        """
        List all assets (tickers) registered in the database.

        :param db: SQLAlchemy Session.
        :return: List of dicts with asset information.
        :raises ServiceError: If a non-database business error occurs.
        :raises RepositoryError: If database operations fail.
        """
        try:
            assets = self.repository.get_all_assets(db)
            return [
                {
                    "id": asset.id,
                    "ticker": asset.ticker,
                }
                for asset in assets
            ]
        except RepositoryError:
            raise
        except Exception as exc:
            raise ServiceError("Failed to list assets.") from exc
