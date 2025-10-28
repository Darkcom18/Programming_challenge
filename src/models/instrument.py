"""
Instrument model for tradable assets (stocks, bonds, crypto)
"""
from sqlalchemy import Column, String, Enum as SQLEnum, Numeric
from sqlalchemy.orm import relationship

from src.core.database import Base
from src.models.base import BaseModel
from src.constants import InstrumentType


class Instrument(Base, BaseModel):
    """
    Financial instrument model

    Represents tradable assets like stocks, bonds, or cryptocurrencies
    """
    __tablename__ = "instruments"

    # Identification
    symbol = Column(String(20), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    type = Column(SQLEnum(InstrumentType), nullable=False, index=True)

    # Details
    description = Column(String(1000), nullable=True)
    exchange = Column(String(100), nullable=True)  # e.g., "NYSE", "NASDAQ", "Binance"

    # Pricing (cached from exchange)
    current_price = Column(Numeric(precision=15, scale=2), nullable=True)

    # Status
    is_tradable = Column(String, default=True, nullable=False)

    # Relationships
    orders = relationship("Order", back_populates="instrument")
    positions = relationship("Position", back_populates="instrument")

    def __repr__(self) -> str:
        return f"<Instrument(id={self.id}, symbol={self.symbol}, type={self.type})>"
