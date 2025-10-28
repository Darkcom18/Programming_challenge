"""
Multi-Factor Authentication (MFA) schemas

Schemas for TOTP setup, verification, and management.
"""
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from src.models.mfa_method import MFAMethodType


# --- MFA Setup Schemas ---


class MFASetupRequest(BaseModel):
    """
    Request to setup MFA for a user.

    Currently only TOTP is supported.
    """

    method_type: MFAMethodType = Field(
        MFAMethodType.TOTP, description="MFA method type (currently only TOTP supported)"
    )


class MFASetupResponse(BaseModel):
    """
    Response containing MFA setup information.

    For TOTP, includes the secret and QR code URL for
    scanning with authenticator apps.
    """

    method_id: int = Field(..., description="ID of the created MFA method")
    method_type: MFAMethodType
    secret: str = Field(..., description="Base32-encoded TOTP secret (show once, then discard)")
    qr_code_url: str = Field(..., description="QR code URL for scanning with authenticator app")
    backup_codes: List[str] = Field(..., description="Single-use backup codes (save securely)")

    # Instructions for user
    instructions: str = Field(
        default=(
            "1. Scan QR code with authenticator app (Google Authenticator, Authy, etc.)\n"
            "2. Enter 6-digit code from app to verify\n"
            "3. Save backup codes in a secure location"
        )
    )


# --- MFA Verification Schemas ---


class MFAVerifyRequest(BaseModel):
    """Request to verify MFA code"""

    method_id: int = Field(..., description="ID of the MFA method to verify")
    code: str = Field(..., min_length=6, max_length=6, description="6-digit TOTP code or backup code")


class MFAVerifyResponse(BaseModel):
    """Response after MFA verification"""

    verified: bool = Field(..., description="Whether verification succeeded")
    method_type: MFAMethodType
    message: str = Field(default="MFA verified successfully")


class MFALoginRequest(BaseModel):
    """
    MFA code submission during login.

    Used after initial username/password authentication
    when MFA is enabled.
    """

    code: str = Field(..., min_length=6, max_length=6, description="6-digit TOTP code or backup code")
    remember_device: bool = Field(
        default=False, description="Remember this device for 30 days (sets cookie)"
    )


# --- MFA Management Schemas ---


class MFAMethodResponse(BaseModel):
    """Information about an MFA method"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    method_type: MFAMethodType
    is_verified: bool
    verified_at: Optional[datetime]
    last_used_at: Optional[datetime]
    created_at: datetime

    # Never return the actual secret or backup codes
    # Only return masked/obfuscated information


class MFAStatusResponse(BaseModel):
    """Overall MFA status for a user"""

    mfa_enabled: bool = Field(..., description="Whether MFA is enabled for this user")
    mfa_enforced_at: Optional[datetime] = Field(None, description="When MFA was enforced")
    methods: List[MFAMethodResponse] = Field(default_factory=list, description="List of MFA methods")
    verified_methods_count: int = Field(..., description="Number of verified MFA methods")


class MFADisableRequest(BaseModel):
    """
    Request to disable MFA.

    Requires password confirmation for security.
    """

    password: str = Field(..., description="Current password for confirmation")
    method_id: Optional[int] = Field(
        None, description="Specific method to disable (None = disable all)"
    )


class MFABackupCodesResponse(BaseModel):
    """
    Response containing regenerated backup codes.

    Backup codes are single-use codes for account recovery.
    """

    backup_codes: List[str] = Field(..., description="New backup codes (replace old ones)")
    message: str = Field(
        default="Backup codes regenerated. Old codes are now invalid. Save these in a secure location."
    )


# --- MFA Challenge Schemas ---


class MFAChallengeResponse(BaseModel):
    """
    Response when MFA is required.

    Returned during login when user has MFA enabled.
    """

    mfa_required: bool = True
    challenge_token: str = Field(..., description="Temporary token for MFA challenge")
    methods: List[MFAMethodType] = Field(..., description="Available MFA methods")
    message: str = Field(default="MFA verification required. Please provide your authentication code.")


# TODO (Part II): Implement TOTP generation and verification
# - Use pyotp library for TOTP operations
# - Generate QR code using qrcode library
# - Implement time window tolerance (±1 period)
# - Prevent code reuse within same time window

# TODO (Part II): Implement backup codes
# - Generate 10 random alphanumeric codes
# - Hash codes with bcrypt before storing
# - Mark codes as used after consumption
# - Allow regeneration (invalidates old codes)

# TODO (Part II): Add device trust/remember functionality
# - Generate device token on successful MFA
# - Store in secure HTTP-only cookie
# - 30-day expiration
# - Option to view and revoke trusted devices

# TODO (Part II): Add SMS/Email MFA support
# - Integrate with Twilio for SMS
# - Generate 6-digit codes with 5-minute expiration
# - Rate limit code generation
# - Track delivery status

# TODO (Part II): Implement MFA recovery flow
# - Account recovery with backup codes
# - Admin-assisted recovery
# - Email verification for MFA reset
# - Audit all recovery attempts
