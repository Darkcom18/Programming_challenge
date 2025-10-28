"""
User model for authentication and profile management
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, Column, DateTime, String
from sqlalchemy.orm import relationship

from src.core.database import Base
from src.models.base import BaseModel


class User(Base, BaseModel):
    """
    User account model

    Represents a user who can invest through the brokerage platform

    New Security Fields (Part I):
        mfa_enabled: Whether MFA is enabled for this user
        mfa_enforced_at: When MFA was enforced (for tracking)
    """

    __tablename__ = "users"

    # Authentication
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)

    # Profile
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    phone_number = Column(String(20), nullable=True)

    # Multi-Factor Authentication (Part I)
    mfa_enabled = Column(Boolean, default=False, nullable=False)
    mfa_enforced_at = Column(DateTime, nullable=True)

    # Relationships
    bank_accounts = relationship("BankAccount", back_populates="user", cascade="all, delete-orphan")
    transactions = relationship("Transaction", back_populates="user", cascade="all, delete-orphan")
    orders = relationship("Order", back_populates="user", cascade="all, delete-orphan")
    positions = relationship("Position", back_populates="user", cascade="all, delete-orphan")

    # New security relationships (Part I)
    mfa_methods = relationship("MFAMethod", back_populates="user", cascade="all, delete-orphan")
    idempotency_keys = relationship("IdempotencyKey", back_populates="user", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="user")

    def __repr__(self) -> str:
        return f"<User(id={self.id}, email={self.email})>"

    @property
    def full_name(self) -> str:
        """Get user's full name"""
        return f"{self.first_name} {self.last_name}"

    def enable_mfa(self) -> None:
        """Enable MFA for this user"""
        self.mfa_enabled = True
        self.mfa_enforced_at = datetime.utcnow()

    def disable_mfa(self) -> None:
        """Disable MFA for this user"""
        self.mfa_enabled = False
        self.mfa_enforced_at = None


# TODO (Part II): Implement MFA enforcement policy
# - Force MFA for high-value accounts (balance > threshold)
# - Grace period for MFA setup (e.g., 30 days)
# - Restrict operations if MFA not enabled after grace period

# TODO (Part II): Add account security features
# - Track last login timestamp
# - Track failed login attempts (rate limiting)
# - Account lockout after N failed attempts
# - Password expiration policy
# - Require strong passwords (complexity rules)
