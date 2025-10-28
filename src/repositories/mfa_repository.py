"""
MFA Method Repository

Data access layer for multi-factor authentication methods.
"""
from typing import List, Optional

from sqlalchemy.orm import Session

from src.models.mfa_method import MFAMethod, MFAMethodType
from src.repositories.base import BaseRepository


class MFAMethodRepository(BaseRepository[MFAMethod]):
    """Repository for MFA method operations"""

    def __init__(self):
        super().__init__(MFAMethod)

    def get_by_user(self, db: Session, user_id: int) -> List[MFAMethod]:
        """
        Get all MFA methods for a user.

        Args:
            db: Database session
            user_id: User ID

        Returns:
            List of MFA methods

        Example:
            methods = repo.get_by_user(db, user_id=123)
            for method in methods:
                print(f"{method.method_type}: verified={method.is_verified}")
        """
        return db.query(self.model).filter(self.model.user_id == user_id).all()

    def get_verified_methods(self, db: Session, user_id: int) -> List[MFAMethod]:
        """
        Get verified MFA methods for a user.

        Args:
            db: Database session
            user_id: User ID

        Returns:
            List of verified MFA methods

        Example:
            verified = repo.get_verified_methods(db, user_id=123)
            if not verified:
                # User has no verified MFA methods
                prompt_mfa_setup()
        """
        return (
            db.query(self.model)
            .filter(self.model.user_id == user_id, self.model.is_verified == True)
            .all()
        )

    def get_by_type(
        self, db: Session, user_id: int, method_type: MFAMethodType
    ) -> Optional[MFAMethod]:
        """
        Get MFA method by user and type.

        Args:
            db: Database session
            user_id: User ID
            method_type: MFA method type (TOTP, SMS, EMAIL)

        Returns:
            MFA method if found, None otherwise

        Example:
            totp = repo.get_by_type(db, user_id=123, method_type=MFAMethodType.TOTP)
            if totp:
                # User has TOTP configured
                verify_totp_code(totp, code)
        """
        return (
            db.query(self.model)
            .filter(self.model.user_id == user_id, self.model.method_type == method_type)
            .first()
        )

    def get_primary_method(self, db: Session, user_id: int) -> Optional[MFAMethod]:
        """
        Get primary (most recently used) verified MFA method.

        Args:
            db: Database session
            user_id: User ID

        Returns:
            Primary MFA method or None

        Example:
            primary = repo.get_primary_method(db, user_id=123)
            if primary:
                send_mfa_challenge(primary.method_type)
        """
        return (
            db.query(self.model)
            .filter(self.model.user_id == user_id, self.model.is_verified == True)
            .order_by(self.model.last_used_at.desc().nulls_last())
            .first()
        )

    def delete_by_user(self, db: Session, user_id: int, method_id: int) -> Optional[MFAMethod]:
        """
        Delete specific MFA method for a user.

        Args:
            db: Database session
            user_id: User ID
            method_id: Method ID to delete

        Returns:
            Deleted method or None if not found

        Example:
            deleted = repo.delete_by_user(db, user_id=123, method_id=456)
            if deleted:
                logger.info(f"Deleted MFA method {deleted.method_type}")
        """
        method = (
            db.query(self.model)
            .filter(self.model.id == method_id, self.model.user_id == user_id)
            .first()
        )
        if method:
            db.delete(method)
            db.commit()
        return method

    def delete_all_by_user(self, db: Session, user_id: int) -> int:
        """
        Delete all MFA methods for a user.

        Args:
            db: Database session
            user_id: User ID

        Returns:
            Number of methods deleted

        Example:
            count = repo.delete_all_by_user(db, user_id=123)
            logger.info(f"Deleted {count} MFA methods for user {user_id}")
        """
        count = db.query(self.model).filter(self.model.user_id == user_id).delete()
        db.commit()
        return count


# Global repository instance
mfa_repository = MFAMethodRepository()


# TODO (Part II): Add secret encryption/decryption
# - Encrypt secrets before storing
# - Decrypt on retrieval
# - Use Fernet or AES-256
# - Store encryption key in environment variable

# TODO (Part II): Add backup code management
# - Store backup codes hashed (like passwords)
# - Track which codes have been used
# - Regenerate codes on demand

# TODO (Part II): Add usage statistics
# - Track verification attempts
# - Monitor failure rates per method
# - Alert on suspicious patterns
