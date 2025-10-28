"""
Application constants and enums
"""
from enum import Enum


class InstrumentType(str, Enum):
    """Types of financial instruments"""
    STOCK = "stock"
    BOND = "bond"
    CRYPTOCURRENCY = "cryptocurrency"


class TransactionType(str, Enum):
    """Types of transactions"""
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    BUY = "buy"
    SELL = "sell"


class OrderStatus(str, Enum):
    """Order execution status"""
    PENDING = "pending"
    EXECUTED = "executed"
    CANCELLED = "cancelled"
    FAILED = "failed"


class OrderType(str, Enum):
    """Order types"""
    MARKET = "market"
    LIMIT = "limit"


class OrderSide(str, Enum):
    """Buy or sell side"""
    BUY = "buy"
    SELL = "sell"


class TransactionStatus(str, Enum):
    """Transaction status"""
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REVERSED = "reversed"
