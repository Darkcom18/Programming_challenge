"""
Idempotency Key Model

Prevents duplicate operations by tracking unique request identifiers.
Ensures that retried requests don't cause unintended side effects.

Example Usage:
    # Client sends request with header:
    # X-Idempotency-Key: 550e8400-e29b-41d4-a716-446655440000

    # First request: Creates order #123
    # Retry: Returns cached result (order #123) without creating duplicate

    # In service layer:
    idempotency_key = IdempotencyKey(
        user_id=user.id,
        scope="order",
        key="550e8400-e29b-41d4-a716-446655440000",
        result_ref_type="order",
        result_ref_id=123,
        expires_at=datetime.utcnow() + timedelta(hours=24)
    )
"""
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship

from src.core.database import Base


class IdempotencyKey(Base):
    """
    Idempotency key for preventing duplicate operations.

    Stores the result of an operation keyed by a unique identifier.
    If the same key is used again within the expiration window,
    the stored result is returned instead of re-executing the operation.

    Attributes:
        id: Primary key
        user_id: User who initiated the operation
        scope: Operation type (e.g., "order", "deposit", "withdrawal")
        key: Unique idempotency key from client (UUID recommended)
        result_ref_type: Type of result resource (e.g., "order", "transaction")
        result_ref_id: ID of the result resource
        expires_at: When this key expires and can be reused
        created_at: When the operation was first executed

    Relationships:
        user: The user who owns this idempotency key

    Database Indexes:
        - Unique constraint on (user_id, scope, key)
        - Ensures one operation per user per scope per key
    """

    __tablename__ = "idempotency_keys"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    # Scope of the operation (e.g., "order", "deposit", "withdrawal")
    scope = Column(String(32), nullable=False, index=True)

    # The idempotency key from the client (UUID recommended)
    key = Column(String(128), nullable=False, index=True)

    # Reference to the result resource
    result_ref_type = Column(String(32), nullable=True)  # e.g., "order", "transaction"
    result_ref_id = Column(Integer, nullable=True)

    # Expiration time (after which the key can be reused)
    expires_at = Column(DateTime, nullable=False, index=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="idempotency_keys")

    # Unique constraint: one key per user per scope
    __table_args__ = (
        UniqueConstraint("user_id", "scope", "key", name="uq_user_scope_key"),
    )

    def __repr__(self) -> str:
        return f"<IdempotencyKey(id={self.id}, user_id={self.user_id}, scope={self.scope}, key={self.key[:8]}...)>"

    @property
    def is_expired(self) -> bool:
        """Check if this idempotency key has expired."""
        return datetime.utcnow() > self.expires_at

    @staticmethod
    def default_expiration(hours: int = 24) -> datetime:
        """
        Calculate default expiration time.

        Args:
            hours: Number of hours until expiration (default: 24)

        Returns:
            Datetime object for expiration
        """
        return datetime.utcnow() + timedelta(hours=hours)


# TODO (Part II): Implement automatic cleanup of expired keys
# - Background task to delete expired idempotency keys
# - Configurable retention period
# - Consider partitioning by created_at for performance

# TODO (Part II): Add distributed lock support
# - For high-concurrency scenarios
# - Prevent race conditions in key creation
# - Consider using PostgreSQL advisory locks or Redis

# TODO (Part II): Add metrics/monitoring
# - Track idempotency key hit rate
# - Alert on unusual patterns (same key across users)
# - Monitor expiration cleanup performance
