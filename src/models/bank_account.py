"""
Bank account model for deposits and withdrawals
"""
from sqlalchemy import Column, String, Integer, Boolean, ForeignKey, Numeric
from sqlalchemy.orm import relationship

from src.core.database import Base
from src.models.base import BaseModel


class BankAccount(Base, BaseModel):
    """
    Linked bank account model

    Represents a user's linked bank account for funding their brokerage account
    """
    __tablename__ = "bank_accounts"

    # Foreign key
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    # Bank details
    account_name = Column(String(255), nullable=False)
    account_number = Column(String(50), nullable=False)
    routing_number = Column(String(50), nullable=False)
    bank_name = Column(String(255), nullable=False)

    # Status
    is_verified = Column(Boolean, default=False, nullable=False)
    is_primary = Column(Boolean, default=False, nullable=False)

    # Balance tracking (cached from transactions)
    balance = Column(Numeric(precision=15, scale=2), default=0, nullable=False)

    # Relationships
    user = relationship("User", back_populates="bank_accounts")

    def __repr__(self) -> str:
        return f"<BankAccount(id={self.id}, user_id={self.user_id}, bank={self.bank_name})>"
