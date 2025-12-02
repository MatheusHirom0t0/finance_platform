"""Database configuration module."""

from pathlib import Path

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Float,
    UniqueConstraint,
    ForeignKey,
)
from sqlalchemy.orm import declarative_base, sessionmaker, relationship, Session


DB_PATH = Path(__file__).resolve().parent.parent.parent / "stocks.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


class Asset(Base):
    """
    Asset table.

    Represents a stock ticker. There is a single row per distinct ticker.
    """

    __tablename__ = "assets"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String, unique=True, index=True, nullable=False)

    prices = relationship("Price", back_populates="asset")


class Price(Base):
    """
    Price table.

    Represents a daily price entry for a given asset. Each row is uniquely
    identified by (asset_id, date).
    """

    __tablename__ = "prices"

    id = Column(Integer, primary_key=True, index=True)
    asset_id = Column(Integer, ForeignKey("assets.id"), nullable=False, index=True)
    date = Column(String, nullable=False, index=True)

    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    close = Column(Float)
    volume = Column(Integer)

    asset = relationship("Asset", back_populates="prices")

    __table_args__ = (UniqueConstraint("asset_id", "date", name="uix_asset_date"),)


Base.metadata.create_all(bind=engine)


def get_db():
    """
    FastAPI dependency that yields a SQLAlchemy Session.

    This function is responsible only for opening and closing the session.
    All database operations must be implemented in the Repository layer.
    """
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
