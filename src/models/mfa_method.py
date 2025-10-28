"""
Multi-Factor Authentication (MFA) Method Model

Stores MFA configuration for users including TOTP secrets, SMS numbers, etc.
Supports multiple MFA methods per user for backup/recovery.

Example Usage:
    # Setup TOTP for user:
    mfa_method = MFAMethod(
        user_id=user.id,
        method_type=MFAMethodType.TOTP,
        secret=encrypted_totp_secret,
        backup_codes="CODE1,CODE2,CODE3",  # Encrypted
        is_verified=False
    )

    # After user scans QR and enters first code:
    mfa_method.is_verified = True
    mfa_method.verified_at = datetime.utcnow()
"""
from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import Boolean, Column, DateTime, Enum as SQLEnum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from src.core.database import Base


class MFAMethodType(str, Enum):
    """
    Supported MFA method types.

    TOTP: Time-based One-Time Password (Google Authenticator, Authy, etc.)
    SMS: SMS-based verification (future implementation)
    EMAIL: Email-based verification (future implementation)
    """

    TOTP = "TOTP"  # Time-based One-Time Password (RFC 6238)
    SMS = "SMS"  # SMS-based verification
    EMAIL = "EMAIL"  # Email-based verification


class MFAMethod(Base):
    """
    Multi-Factor Authentication method configuration.

    Stores encrypted secrets and configuration for each MFA method
    a user has enabled. Users can have multiple methods for redundancy.

    Attributes:
        id: Primary key
        user_id: User who owns this MFA method
        method_type: Type of MFA (TOTP, SMS, EMAIL)
        secret: Encrypted secret (TOTP secret, phone number, etc.)
        backup_codes: Encrypted comma-separated list of backup codes
        is_verified: Whether this method has been verified
        verified_at: When this method was verified
        last_used_at: When this method was last used successfully
        created_at: When this method was created

    Relationships:
        user: The user who owns this MFA method

    Security Notes:
        - secret and backup_codes MUST be encrypted at rest
        - Use application-level encryption (e.g., Fernet, AES-256)
        - Never log or return decrypted secrets in API responses
        - Rotate encryption keys periodically
    """

    __tablename__ = "mfa_methods"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    # Method type (TOTP, SMS, EMAIL)
    method_type = Column(SQLEnum(MFAMethodType), nullable=False)

    # Encrypted secret (TOTP secret, phone number hash, etc.)
    # TODO (Part II): Implement encryption/decryption with Fernet or similar
    secret = Column(String(255), nullable=False)

    # Encrypted backup codes (comma-separated)
    # TODO (Part II): Generate secure random codes, store hashed
    backup_codes = Column(Text, nullable=True)

    # Verification status
    is_verified = Column(Boolean, default=False, nullable=False)
    verified_at = Column(DateTime, nullable=True)

    # Usage tracking
    last_used_at = Column(DateTime, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="mfa_methods")

    def __repr__(self) -> str:
        return f"<MFAMethod(id={self.id}, user_id={self.user_id}, type={self.method_type}, verified={self.is_verified})>"

    def mark_verified(self) -> None:
        """Mark this MFA method as verified."""
        self.is_verified = True
        self.verified_at = datetime.utcnow()

    def mark_used(self) -> None:
        """Update last_used_at timestamp."""
        self.last_used_at = datetime.utcnow()

    @property
    def is_active(self) -> bool:
        """Check if this MFA method is active (verified)."""
        return self.is_verified


# TODO (Part II): Implement TOTP verification
# - Use pyotp library for TOTP generation/verification
# - Generate QR code for easy enrollment
# - Implement time window tolerance (±1 period)
# - Prevent TOTP reuse within same time window

# TODO (Part II): Implement backup codes
# - Generate 10 single-use backup codes
# - Store hashed (bcrypt) like passwords
# - Allow user to regenerate codes
# - Mark codes as used after consumption

# TODO (Part II): Implement encryption for secrets
# - Use Fernet (symmetric encryption) from cryptography library
# - Store encryption key in environment variable (rotate periodically)
# - Encrypt before save, decrypt on read
# - Example:
#   from cryptography.fernet import Fernet
#   cipher = Fernet(settings.MFA_ENCRYPTION_KEY)
#   encrypted = cipher.encrypt(secret.encode())

# TODO (Part II): Add SMS/Email support
# - Integrate with Twilio for SMS
# - Use existing email service for email codes
# - Generate 6-digit codes with expiration
# - Rate limit code generation (max 3 per 15 minutes)

# TODO (Part II): Add MFA recovery flow
# - Allow account recovery with backup codes
# - Support admin-assisted recovery
# - Implement "trusted device" cookies
# - Add MFA reset via email verification

# TODO (Part II): Add audit logging
# - Log all MFA verification attempts (success/failure)
# - Track backup code usage
# - Alert on suspicious patterns (multiple failures)
# - Integrate with audit_logs table
