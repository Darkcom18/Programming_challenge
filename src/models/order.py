"""
Order model for buy/sell orders
"""
from sqlalchemy import Column, DateTime, Enum as SQLEnum, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import relationship

from src.constants import OrderSide, OrderStatus, OrderType
from src.core.database import Base
from src.models.base import BaseModel


class Order(Base, BaseModel):
    """
    Order model

    Represents buy/sell orders for instruments

    New Reliability Fields (Part I):
        retry_count: Number of execution retry attempts
        last_retry_at: Timestamp of last retry attempt
    """

    __tablename__ = "orders"

    # Foreign keys
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    instrument_id = Column(Integer, ForeignKey("instruments.id", ondelete="CASCADE"), nullable=False)

    # Order details
    side = Column(SQLEnum(OrderSide), nullable=False, index=True)  # BUY or SELL
    type = Column(SQLEnum(OrderType), nullable=False)  # MARKET or LIMIT
    status = Column(SQLEnum(OrderStatus), default=OrderStatus.PENDING, nullable=False, index=True)

    # Pricing
    quantity = Column(Numeric(precision=15, scale=8), nullable=False)  # Amount of instrument
    limit_price = Column(Numeric(precision=15, scale=2), nullable=True)  # For limit orders
    executed_price = Column(Numeric(precision=15, scale=2), nullable=True)  # Actual execution price
    total_amount = Column(Numeric(precision=15, scale=2), nullable=True)  # Total cost/proceeds

    # Execution tracking
    filled_quantity = Column(Numeric(precision=15, scale=8), default=0, nullable=False)
    exchange_order_id = Column(String(100), nullable=True)  # External order ID from exchange

    # Retry tracking (Part I)
    retry_count = Column(Integer, default=0, nullable=False)
    last_retry_at = Column(DateTime, nullable=True)

    # Relationships
    user = relationship("User", back_populates="orders")
    instrument = relationship("Instrument", back_populates="orders")
    transactions = relationship("Transaction", back_populates="order")

    def __repr__(self) -> str:
        return f"<Order(id={self.id}, side={self.side}, instrument_id={self.instrument_id}, status={self.status})>"

    def increment_retry(self) -> None:
        """Increment retry count and update timestamp"""
        from datetime import datetime

        self.retry_count += 1
        self.last_retry_at = datetime.utcnow()

    @property
    def is_partially_filled(self) -> bool:
        """Check if order is partially filled"""
        return self.filled_quantity > 0 and self.filled_quantity < self.quantity

    @property
    def is_fully_filled(self) -> bool:
        """Check if order is fully filled"""
        return self.filled_quantity >= self.quantity


# TODO (Part II): Implement order retry logic
# - Exponential backoff for failed orders
# - Max retry limit (e.g., 3 attempts)
# - Alert on repeated failures
# - Track failure reasons

# TODO (Part II): Add partial fill support
# - Track filled_quantity separately
# - Update position incrementally
# - Support partial cancellation
# - Calculate average fill price

# TODO (Part II): Implement limit order matching
# - Order book management
# - Price-time priority matching
# - Partial fills at different prices
# - Time-in-force options (GTC, IOC, FOK)

# TODO (Part II): Add order validation
# - Prevent wash trading (buying and selling same instrument)
# - Position size limits
# - Daily trade count limits
# - Price collar checks (prevent fat finger errors)
