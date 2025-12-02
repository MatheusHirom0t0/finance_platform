"""Controller module for assets."""

from typing import List, Dict

from sqlalchemy.orm import Session

from app.services.asset_service import AssetService
from app.core.exceptions import (
    ServiceError,
    RepositoryError,
    to_http_exception,
)


class AssetController:
    """
    Controller for asset-related operations.

    This layer receives inbound parameters from the router, delegates work
    to the AssetService, and shapes the response payload to be returned by
    the API. It is also responsible for translating domain errors into
    HTTPException instances.
    """

    def __init__(self) -> None:
        """
        Initialize AssetController with its underlying service instance.
        """
        self.service = AssetService()

    def list_assets(self, db: Session) -> List[Dict]:
        """
        List all assets registered in the database.

        :param db: SQLAlchemy Session.
        :return: List of dicts with asset data.
        :raises HTTPException: For internal errors.
        """
        try:
            return self.service.list_assets(db)

        except (ServiceError, RepositoryError) as exc:
            raise to_http_exception(exc, context="read") from exc
