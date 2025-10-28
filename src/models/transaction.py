"""
Transaction model for deposits, withdrawals, and trades
"""
from sqlalchemy import Column, Enum as SQLEnum, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import relationship

from src.constants import TransactionStatus, TransactionType
from src.core.database import Base
from src.models.base import BaseModel


class Transaction(Base, BaseModel):
    """
    Transaction model

    Represents all monetary transactions:
    - Deposits (cash in)
    - Withdrawals (cash out)
    - Trades (buy/sell instruments)

    New Security Fields (Part I):
        idempotency_key: Links to idempotency key for duplicate prevention
    """

    __tablename__ = "transactions"

    # Foreign keys
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    bank_account_id = Column(Integer, ForeignKey("bank_accounts.id", ondelete="SET NULL"), nullable=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="SET NULL"), nullable=True)

    # Transaction details
    type = Column(SQLEnum(TransactionType), nullable=False, index=True)
    status = Column(SQLEnum(TransactionStatus), default=TransactionStatus.PENDING, nullable=False)
    amount = Column(Numeric(precision=15, scale=2), nullable=False)

    # Additional info
    description = Column(String(500), nullable=True)
    reference_id = Column(String(100), nullable=True, unique=True)  # External reference

    # Idempotency (Part I)
    idempotency_key = Column(String(128), nullable=True, index=True)

    # Relationships
    user = relationship("User", back_populates="transactions")
    bank_account = relationship("BankAccount")
    order = relationship("Order", back_populates="transactions")

    def __repr__(self) -> str:
        return f"<Transaction(id={self.id}, type={self.type}, amount={self.amount}, status={self.status})>"


# TODO (Part II): Implement idempotent transaction creation
# - Check idempotency_key before creating transaction
# - Return existing transaction if key matches
# - Implement in transaction service layer

# TODO (Part II): Add transaction reversal support
# - Create REVERSAL transaction type
# - Link to original transaction
# - Update balances accordingly
# - Track reversal reason

# TODO (Part II): Implement transaction notifications
# - Send email on deposit/withdrawal
# - Push notification for trades
# - SMS for large transactions
# - Configurable notification preferences
