"""
MFA API Routes - Fully Implemented

Multi-Factor Authentication endpoints with TOTP support.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.api.dependencies import get_current_user, get_db
from src.core.security import verify_password
from src.models.user import User
from src.schemas.mfa import (
    MFABackupCodesResponse,
    MFADisableRequest,
    MFASetupRequest,
    MFASetupResponse,
    MFAStatusResponse,
    MFAVerifyRequest,
    MFAVerifyResponse,
)
from src.services.mfa_service import mfa_service

router = APIRouter(prefix="/mfa", tags=["MFA"])


@router.post("/setup", response_model=MFASetupResponse, status_code=status.HTTP_201_CREATED)
async def setup_mfa(
    request: MFASetupRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Setup TOTP-based MFA for current user.

    Returns:
        - method_id: ID of created MFA method
        - secret: TOTP secret (save this in authenticator app)
        - qr_code_uri: URI for QR code generation
        - backup_codes: One-time backup codes for account recovery

    Note: The secret and backup codes are only returned once. Save them securely.
    """
    try:
        method, secret, qr_uri, backup_codes = mfa_service.setup_totp(db, current_user.id)

        return MFASetupResponse(
            method_id=method.id,
            secret=secret,
            qr_code_uri=qr_uri,
            backup_codes=backup_codes,
            message="MFA setup initiated. Scan QR code with authenticator app and verify."
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/verify", response_model=MFAVerifyResponse)
async def verify_mfa(
    request: MFAVerifyRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Verify MFA code to complete setup or confirm MFA during login.

    Provide the 6-digit code from your authenticator app.
    """
    try:
        mfa_service.verify_totp(
            db,
            user_id=current_user.id,
            method_id=request.method_id,
            code=request.code
        )

        return MFAVerifyResponse(
            verified=True,
            message="MFA verified successfully. MFA is now enabled for your account."
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )


@router.get("/status", response_model=MFAStatusResponse)
async def get_mfa_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get MFA status for current user.

    Returns list of configured MFA methods and their verification status.
    """
    status_data = mfa_service.get_user_mfa_status(db, current_user.id)

    return MFAStatusResponse(
        mfa_enabled=status_data["mfa_enabled"],
        mfa_enforced_at=status_data["mfa_enforced_at"],
        methods=status_data["methods"],
        verified_count=status_data["verified_count"]
    )


@router.post("/disable", response_model=dict)
async def disable_mfa(
    request: MFADisableRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Disable MFA for current user.

    Requires password confirmation for security.
    """
    # Verify password
    if not verify_password(request.password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid password"
        )

    try:
        mfa_service.disable_mfa(db, current_user.id)

        return {
            "success": True,
            "message": "MFA has been disabled for your account"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/backup-codes/regenerate", response_model=MFABackupCodesResponse)
async def regenerate_backup_codes(
    method_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Regenerate backup codes for MFA recovery.

    Invalidates old codes and generates new ones.
    This requires passing the method_id as a query parameter.
    """
    try:
        new_codes = mfa_service.regenerate_backup_codes(db, current_user.id, method_id)

        return MFABackupCodesResponse(
            backup_codes=new_codes,
            message="New backup codes generated. Save these securely - old codes are now invalid."
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.post("/verify-backup-code", response_model=MFAVerifyResponse)
async def verify_backup_code(
    code: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Verify backup code for account recovery.

    Backup codes can be used instead of TOTP codes and are single-use.
    """
    try:
        mfa_service.verify_backup_code(db, current_user.id, code)

        return MFAVerifyResponse(
            verified=True,
            message="Backup code verified successfully. This code has been consumed."
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )
