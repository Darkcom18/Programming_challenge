"""
Idempotency schemas for request/response validation

These schemas are used for idempotency key management endpoints
and internal service layer validation.
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class IdempotencyKeyBase(BaseModel):
    """Base idempotency key schema"""

    scope: str = Field(..., max_length=32, description="Operation scope (e.g., 'order', 'deposit')")
    key: str = Field(..., max_length=128, description="Unique idempotency key (UUID recommended)")


class IdempotencyKeyCreate(IdempotencyKeyBase):
    """
    Schema for creating an idempotency key.

    Used internally by services when processing requests
    with X-Idempotency-Key header.
    """

    user_id: int = Field(..., description="User ID who owns this key")
    result_ref_type: Optional[str] = Field(None, max_length=32, description="Type of result resource")
    result_ref_id: Optional[int] = Field(None, description="ID of result resource")
    expires_at: datetime = Field(..., description="When this key expires")


class IdempotencyKeyResponse(IdempotencyKeyBase):
    """
    Schema for idempotency key response.

    Returns information about a stored idempotency key.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    result_ref_type: Optional[str]
    result_ref_id: Optional[int]
    expires_at: datetime
    created_at: datetime

    @property
    def is_expired(self) -> bool:
        """Check if this key has expired"""
        return datetime.utcnow() > self.expires_at


class IdempotentRequest(BaseModel):
    """
    Mixin schema for requests that support idempotency.

    Include this in request schemas that should be idempotent.

    Example:
        class CreateOrderRequest(IdempotentRequest):
            instrument_id: int
            side: OrderSide
            quantity: Decimal
    """

    idempotency_key: Optional[str] = Field(
        None,
        max_length=128,
        description="Idempotency key for this request (recommended: UUID v4)",
        examples=["550e8400-e29b-41d4-a716-446655440000"],
    )


class IdempotencyConflict(BaseModel):
    """
    Schema for idempotency conflict response.

    Returned when a request uses an idempotency key
    that was already processed.
    """

    detail: str = "Request with this idempotency key already processed"
    existing_result_type: Optional[str] = Field(None, description="Type of existing result")
    existing_result_id: Optional[int] = Field(None, description="ID of existing result")
    original_request_time: datetime = Field(..., description="When original request was processed")


# TODO (Part II): Add idempotency key management endpoints
# - GET /idempotency-keys - List user's idempotency keys
# - DELETE /idempotency-keys/{id} - Manually expire a key
# - GET /idempotency-keys/{scope}/{key} - Check key status

# TODO (Part II): Implement automatic cleanup
# - Background task to delete expired keys
# - Configurable retention period
# - Metrics on key usage and expiration

# TODO (Part II): Add validation rules
# - Validate key format (UUID recommended)
# - Scope-specific expiration periods
# - Maximum keys per user
