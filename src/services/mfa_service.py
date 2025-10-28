"""MFA Service - Full Implementation"""
import base64
import hashlib
import io
import secrets
from typing import List, Optional, Tuple

import pyotp
import qrcode
from cryptography.fernet import Fernet
from sqlalchemy.orm import Session

from src.core.config import settings
from src.core.exceptions import AuthenticationError, NotFoundError, ValidationError
from src.models.mfa_method import MFAMethod, MFAMethodType
from src.models.user import User
from src.repositories.mfa_repository import mfa_repository
from src.repositories.user_repository import user_repository


class MFAService:
    """Service for managing multi-factor authentication"""

    def __init__(self):
        """Initialize MFA service with encryption key"""
        # Use encryption key from settings or generate one
        if settings.MFA_ENCRYPTION_KEY and len(settings.MFA_ENCRYPTION_KEY) == 32:
            self.cipher = Fernet(base64.urlsafe_b64encode(settings.MFA_ENCRYPTION_KEY.encode()[:32]))
        else:
            # Generate a key for development (in production, use proper key management)
            key = Fernet.generate_key()
            self.cipher = Fernet(key)

    def _encrypt_secret(self, secret: str) -> str:
        """Encrypt MFA secret for storage"""
        return self.cipher.encrypt(secret.encode()).decode()

    def _decrypt_secret(self, encrypted_secret: str) -> str:
        """Decrypt MFA secret from storage"""
        return self.cipher.decrypt(encrypted_secret.encode()).decode()

    def _generate_backup_codes(self, count: int = 8) -> List[str]:
        """Generate random backup codes"""
        codes = []
        for _ in range(count):
            # Generate 8-character alphanumeric codes
            code = secrets.token_hex(4).upper()
            codes.append(f"{code[:4]}-{code[4:]}")
        return codes

    def _hash_backup_code(self, code: str) -> str:
        """Hash backup code for secure storage"""
        return hashlib.sha256(code.encode()).hexdigest()

    def setup_totp(
        self, db: Session, user_id: int
    ) -> Tuple[MFAMethod, str, str, List[str]]:
        """
        Setup TOTP for a user

        Returns:
            - MFAMethod: Created MFA method record
            - str: TOTP secret (plaintext, only returned once)
            - str: QR code URL for authenticator apps
            - List[str]: Backup codes (plaintext, only returned once)
        """
        # Check if TOTP already configured
        existing = mfa_repository.get_by_type(db, user_id, MFAMethodType.TOTP)
        if existing and existing.is_verified:
            raise ValidationError("TOTP already configured for this user")

        # Get user details
        user = user_repository.get(db, user_id)
        if not user:
            raise NotFoundError("User not found")

        # Generate TOTP secret (base32 encoded)
        secret = pyotp.random_base32()

        # Create TOTP URI for QR code
        totp = pyotp.TOTP(secret)
        provisioning_uri = totp.provisioning_uri(
            name=user.email,
            issuer_name=settings.MFA_ISSUER
        )

        # Generate backup codes
        backup_codes = self._generate_backup_codes()

        # Hash backup codes for storage
        hashed_codes = [self._hash_backup_code(code) for code in backup_codes]

        # Encrypt secret for storage
        encrypted_secret = self._encrypt_secret(secret)

        # Delete existing unverified TOTP if any
        if existing and not existing.is_verified:
            mfa_repository.delete_by_user(db, user_id, existing.id)

        # Create MFA method record
        mfa_method = mfa_repository.create(
            db,
            user_id=user_id,
            method_type=MFAMethodType.TOTP,
            secret=encrypted_secret,
            backup_codes=",".join(hashed_codes),
            is_verified=False,
        )

        # Return plaintext secret and codes (only time they're available)
        return mfa_method, secret, provisioning_uri, backup_codes

    def verify_totp(
        self, db: Session, user_id: int, method_id: int, code: str
    ) -> bool:
        """
        Verify TOTP code to complete setup or during login

        Args:
            user_id: User ID
            method_id: MFA method ID
            code: 6-digit TOTP code from authenticator app

        Returns:
            True if verification successful

        Raises:
            NotFoundError: MFA method not found
            ValidationError: Invalid method type
            AuthenticationError: Invalid code
        """
        method = mfa_repository.get(db, method_id)
        if not method or method.user_id != user_id:
            raise NotFoundError("MFA method not found")

        if method.method_type != MFAMethodType.TOTP:
            raise ValidationError("Method is not TOTP")

        # Decrypt secret
        secret = self._decrypt_secret(method.secret)

        # Verify TOTP code (allows 1 time window before/after for clock skew)
        totp = pyotp.TOTP(secret)
        is_valid = totp.verify(code, valid_window=1)

        if not is_valid:
            raise AuthenticationError("Invalid MFA code")

        # Mark method as verified on first successful verification
        if not method.is_verified:
            method.mark_verified()
            db.commit()

            # Enable MFA for user
            user = user_repository.get(db, user_id)
            if user:
                user.enable_mfa()
                db.commit()

        # Update last used timestamp
        method.mark_used()
        db.commit()

        return True

    def verify_backup_code(
        self, db: Session, user_id: int, code: str
    ) -> bool:
        """
        Verify backup code for account recovery

        Args:
            user_id: User ID
            code: Backup code (e.g., "ABCD-1234")

        Returns:
            True if verification successful

        Raises:
            AuthenticationError: Invalid backup code
        """
        # Get all TOTP methods for user
        methods = mfa_repository.get_by_type(db, user_id, MFAMethodType.TOTP)

        if not methods:
            raise AuthenticationError("No MFA methods found")

        # Hash provided code
        code_hash = self._hash_backup_code(code)

        # Check against all methods
        for method in methods:
            if not method.backup_codes:
                continue

            stored_codes = method.backup_codes.split(",")

            if code_hash in stored_codes:
                # Remove used backup code
                stored_codes.remove(code_hash)
                method.backup_codes = ",".join(stored_codes)
                method.mark_used()
                db.commit()
                return True

        raise AuthenticationError("Invalid backup code")

    def get_user_mfa_status(self, db: Session, user_id: int) -> dict:
        """Get MFA status for a user"""
        user = user_repository.get(db, user_id)
        methods = mfa_repository.get_by_user(db, user_id)
        verified_methods = [m for m in methods if m.is_verified]

        return {
            "mfa_enabled": user.mfa_enabled if user else False,
            "mfa_enforced_at": user.mfa_enforced_at if user else None,
            "methods": [
                {
                    "id": m.id,
                    "type": m.method_type.value,
                    "verified": m.is_verified,
                    "verified_at": m.verified_at,
                    "last_used_at": m.last_used_at,
                }
                for m in methods
            ],
            "verified_count": len(verified_methods),
        }

    def disable_mfa(
        self, db: Session, user_id: int, method_id: Optional[int] = None
    ) -> bool:
        """
        Disable MFA for a user

        Args:
            user_id: User ID
            method_id: Specific method to disable, or None to disable all

        Returns:
            True if successful
        """
        if method_id:
            # Delete specific method
            deleted = mfa_repository.delete_by_user(db, user_id, method_id)
            if not deleted:
                raise NotFoundError("MFA method not found")
        else:
            # Delete all methods
            mfa_repository.delete_all_by_user(db, user_id)

        # Check if user has any remaining verified methods
        remaining_methods = mfa_repository.get_verified_methods(db, user_id)
        if not remaining_methods:
            # Disable MFA for user if no methods remain
            user = user_repository.get(db, user_id)
            if user:
                user.disable_mfa()
                db.commit()

        return True

    def regenerate_backup_codes(
        self, db: Session, user_id: int, method_id: int
    ) -> List[str]:
        """
        Regenerate backup codes for a user

        Args:
            user_id: User ID
            method_id: MFA method ID

        Returns:
            List of new backup codes (plaintext)

        Raises:
            NotFoundError: MFA method not found
        """
        method = mfa_repository.get(db, method_id)
        if not method or method.user_id != user_id:
            raise NotFoundError("MFA method not found")

        # Generate new backup codes
        new_codes = self._generate_backup_codes()

        # Hash for storage
        hashed_codes = [self._hash_backup_code(code) for code in new_codes]

        # Update method
        mfa_repository.update(db, db_obj=method, backup_codes=",".join(hashed_codes))

        return new_codes

    def generate_qr_code_image(self, provisioning_uri: str) -> bytes:
        """
        Generate QR code image from provisioning URI

        Args:
            provisioning_uri: TOTP provisioning URI

        Returns:
            PNG image bytes
        """
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(provisioning_uri)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")

        # Convert to bytes
        img_buffer = io.BytesIO()
        img.save(img_buffer, format='PNG')
        img_buffer.seek(0)

        return img_buffer.getvalue()


mfa_service = MFAService()
