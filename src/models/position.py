"""
Position model for current holdings
"""
from sqlalchemy import Column, Integer, ForeignKey, Numeric
from sqlalchemy.orm import relationship

from src.core.database import Base
from src.models.base import BaseModel


class Position(Base, BaseModel):
    """
    Position model

    Represents a user's current holdings of an instrument
    """
    __tablename__ = "positions"

    # Foreign keys
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    instrument_id = Column(Integer, ForeignKey("instruments.id", ondelete="CASCADE"), nullable=False)

    # Position details
    quantity = Column(Numeric(precision=15, scale=8), nullable=False)  # Current quantity held
    average_cost = Column(Numeric(precision=15, scale=2), nullable=False)  # Average purchase price
    total_cost = Column(Numeric(precision=15, scale=2), nullable=False)  # Total amount invested

    # Relationships
    user = relationship("User", back_populates="positions")
    instrument = relationship("Instrument", back_populates="positions")

    def __repr__(self) -> str:
        return f"<Position(id={self.id}, user_id={self.user_id}, instrument_id={self.instrument_id}, quantity={self.quantity})>"

    @property
    def current_value(self) -> float:
        """Calculate current market value of position"""
        if self.instrument and self.instrument.current_price:
            return float(self.quantity) * float(self.instrument.current_price)
        return 0.0

    @property
    def profit_loss(self) -> float:
        """Calculate unrealized profit/loss"""
        return self.current_value - float(self.total_cost)

    @property
    def profit_loss_percentage(self) -> float:
        """Calculate unrealized profit/loss percentage"""
        if float(self.total_cost) == 0:
            return 0.0
        return (self.profit_loss / float(self.total_cost)) * 100
