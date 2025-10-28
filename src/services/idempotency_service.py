"""
Idempotency Service

Business logic for preventing duplicate operations using idempotency keys.
"""
from datetime import datetime, timedelta
from typing import Any, Dict, Optional, Tuple

from sqlalchemy.orm import Session

from src.core.exceptions import ConflictError
from src.models.idempotency_key import IdempotencyKey
from src.repositories.idempotency_repository import idempotency_repository


class IdempotencyService:
    """
    Service for managing idempotency keys.

    Ensures that retried requests with the same idempotency key
    return the same result without re-executing the operation.
    """

    def check_or_create(
        self,
        db: Session,
        user_id: int,
        scope: str,
        key: str,
        expiration_hours: int = 24,
    ) -> Tuple[Optional[IdempotencyKey], bool]:
        """
        Check if idempotency key exists, create if not.

        Args:
            db: Database session
            user_id: User ID
            scope: Operation scope (e.g., "order", "deposit")
            key: Idempotency key
            expiration_hours: Hours until key expires

        Returns:
            Tuple of (existing_key or None, is_duplicate)
            - If is_duplicate=True, existing_key contains the cached result
            - If is_duplicate=False, proceed with operation

        Example:
            existing, is_duplicate = service.check_or_create(
                db, user_id=123, scope="order", key="uuid-123"
            )
            if is_duplicate:
                # Return cached result
                return get_order(existing.result_ref_id)
            else:
                # Proceed with creating order
                order = create_order(...)
                service.store_result(db, existing, "order", order.id)
        """
        # Check if key already exists
        existing = idempotency_repository.get_by_key(db, user_id, scope, key)

        if existing:
            # Check if expired
            if existing.is_expired:
                # Delete expired key and allow new operation
                # TODO (Part II): Implement expiration cleanup
                # db.delete(existing)
                # db.commit()
                # existing = None
                pass
            else:
                # Key still valid, this is a duplicate request
                return existing, True

        # Create new idempotency key
        if not existing:
            expires_at = IdempotencyKey.default_expiration(expiration_hours)
            existing = idempotency_repository.create(
                db,
                user_id=user_id,
                scope=scope,
                key=key,
                expires_at=expires_at,
            )

        return existing, False

    def store_result(
        self,
        db: Session,
        idempotency_key: IdempotencyKey,
        result_type: str,
        result_id: int,
    ) -> IdempotencyKey:
        """
        Store the result of an operation in the idempotency key.

        Args:
            db: Database session
            idempotency_key: Idempotency key record
            result_type: Type of result (e.g., "order", "transaction")
            result_id: ID of the created resource

        Returns:
            Updated idempotency key

        Example:
            # After successfully creating order
            service.store_result(db, idem_key, "order", order.id)
        """
        return idempotency_repository.update(
            db,
            db_obj=idempotency_key,
            result_ref_type=result_type,
            result_ref_id=result_id,
        )

    def validate_key_format(self, key: str) -> bool:
        """
        Validate idempotency key format.

        Recommended format: UUID v4 (36 characters)

        Args:
            key: Idempotency key to validate

        Returns:
            True if valid, False otherwise

        Example:
            if not service.validate_key_format(key):
                raise ValueError("Invalid idempotency key format")
        """
        # TODO (Part II): Implement UUID validation
        # import uuid
        # try:
        #     uuid.UUID(key, version=4)
        #     return True
        # except ValueError:
        #     return False

        # For now, just check length
        return 8 <= len(key) <= 128

    def get_cached_result(
        self, db: Session, idempotency_key: IdempotencyKey
    ) -> Optional[Dict[str, Any]]:
        """
        Get the cached result from an idempotency key.

        Args:
            db: Database session
            idempotency_key: Idempotency key with result reference

        Returns:
            Dictionary with result information or None

        Example:
            result = service.get_cached_result(db, existing_key)
            if result:
                return result
        """
        if not idempotency_key.result_ref_type or not idempotency_key.result_ref_id:
            return None

        # TODO (Part II): Fetch actual resource based on type
        # if idempotency_key.result_ref_type == "order":
        #     order = order_repository.get(db, idempotency_key.result_ref_id)
        #     return serialize_order(order)
        # elif idempotency_key.result_ref_type == "transaction":
        #     ...

        return {
            "type": idempotency_key.result_ref_type,
            "id": idempotency_key.result_ref_id,
            "cached": True,
        }

    def cleanup_expired(self, db: Session) -> int:
        """
        Clean up expired idempotency keys.

        Should be run as a background task.

        Args:
            db: Database session

        Returns:
            Number of keys deleted

        Example:
            # Background job (e.g., celery task)
            deleted = service.cleanup_expired(db)
            logger.info(f"Cleaned up {deleted} expired idempotency keys")
        """
        # TODO (Part II): Implement cleanup
        return idempotency_repository.cleanup_expired(db)


# Global service instance
idempotency_service = IdempotencyService()


# TODO (Part II): Add distributed locking
# - Prevent race conditions in high-concurrency scenarios
# - Use PostgreSQL advisory locks or Redis locks
# - Example:
#   with advisory_lock(db, key_hash):
#       existing = get_or_create_key()

# TODO (Part II): Implement monitoring
# - Track idempotency hit rate (% of requests that are duplicates)
# - Alert on unusual patterns (same key from different users)
# - Monitor key creation/expiration rates

# TODO (Part II): Add retry logic
# - Handle database errors gracefully
# - Implement exponential backoff
# - Log failures for debugging
