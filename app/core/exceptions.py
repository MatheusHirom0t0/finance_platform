# app/core/exceptions.py
"""
Core exception types and helpers for mapping domain errors to HTTP responses.
"""

from typing import Optional

from fastapi import HTTPException, status


class AppError(Exception):
    """Base class for all application-level errors."""

    pass


class ServiceError(AppError):
    """Generic error for failures in external services/providers (e.g., yfinance)."""

    pass


class RepositoryError(AppError):
    """Generic error for database/repository failures."""

    pass


class InvalidTickerError(AppError):
    """Raised when a ticker is empty or has an invalid format."""

    pass


class TickerNotFoundError(AppError):
    """Raised when external provider does not have data for the given ticker."""

    pass


class NoDataForTickerError(AppError):
    """
    Raised when the application does not have any stored price data
    for a given ticker in the local database.
    """

    pass


def _build_detail(
    code: str,
    message: str,
    ticker: Optional[str] = None,
) -> dict:
    """
    Helper to build a consistent error payload.
    """
    detail = {
        "error": code,
        "message": message,
    }

    if ticker is not None:
        detail["ticker"] = ticker

    return detail


def to_http_exception(
    exc: Exception,
    *,
    ticker: Optional[str] = None,
    context: Optional[str] = None,
) -> HTTPException:
    """
    Map a domain-level exception to an HTTPException.

    :param exc: The raised exception.
    :param ticker: Optional ticker symbol associated with the error.
    :param context: Optional context string ("sync", "read", etc.)
                    used to distinguish status codes when needed.
    :return: HTTPException ready to be raised by controllers.
    """
    if isinstance(exc, HTTPException):
        return exc

    if isinstance(exc, InvalidTickerError):
        return HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=_build_detail(
                code="INVALID_TICKER",
                message=str(exc),
                ticker=ticker,
            ),
        )

    if isinstance(exc, TickerNotFoundError):
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=_build_detail(
                code="TICKER_NOT_FOUND",
                message=str(exc),
                ticker=ticker,
            ),
        )

    if isinstance(exc, NoDataForTickerError):
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=_build_detail(
                code="NO_DATA_FOR_TICKER",
                message=str(exc),
                ticker=ticker,
            ),
        )

    if isinstance(exc, (ServiceError, RepositoryError)):
        if context == "sync":
            return HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=_build_detail(
                    code="PROVIDER_ERROR",
                    message=str(exc),
                    ticker=ticker,
                ),
            )

        return HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=_build_detail(
                code="INTERNAL_ERROR",
                message=str(exc),
                ticker=ticker,
            ),
        )

    return HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail=_build_detail(
            code="UNEXPECTED_ERROR",
            message="An unexpected error occurred.",
            ticker=ticker,
        ),
    )
