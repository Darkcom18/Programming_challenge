"""
External Event Model

Stores webhook events from external providers (payment processors, exchanges, etc.).
Ensures idempotent processing, signature verification, and audit trail.

Example Usage:
    # Receive webhook from payment provider:
    event = ExternalEvent(
        provider="stripe",
        event_type="payment.succeeded",
        external_id="evt_1234567890",
        signature_verified=True,
        payload={
            "amount": 10000,
            "currency": "usd",
            "customer": "cus_abc123"
        },
        processed=False,
        received_at=datetime.utcnow()
    )

    # After processing:
    event.processed = True
    event.processed_at = datetime.utcnow()
"""
from datetime import datetime
from typing import Any, Dict, Optional

from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB

from src.core.database import Base


class ExternalEvent(Base):
    """
    External webhook event from third-party providers.

    Stores raw webhook payloads for idempotent processing and audit trail.
    Prevents duplicate processing of the same event.

    Attributes:
        id: Primary key
        provider: Source provider (e.g., "stripe", "plaid", "binance")
        event_type: Type of event (e.g., "payment.succeeded", "trade.executed")
        external_id: Provider's unique event ID
        signature_verified: Whether webhook signature was verified
        payload: Raw webhook payload as JSON
        processed: Whether this event has been processed
        processed_at: When this event was processed
        processing_error: Error message if processing failed
        retry_count: Number of processing retry attempts
        received_at: When webhook was received

    Database Indexes:
        - Unique constraint on (provider, external_id)
        - Ensures each event is stored only once
        - Index on (provider, processed) for query performance

    Security:
        - Always verify webhook signatures before storing
        - Validate payload schema before processing
        - Use HTTPS endpoints for receiving webhooks
    """

    __tablename__ = "external_events"

    id = Column(Integer, primary_key=True, index=True)

    # Provider identification
    provider = Column(String(32), nullable=False, index=True)  # e.g., "stripe", "plaid"
    event_type = Column(String(50), nullable=False, index=True)  # e.g., "payment.succeeded"

    # External event ID (from provider)
    external_id = Column(String(128), nullable=False)

    # Signature verification
    signature_verified = Column(Boolean, default=False, nullable=False)

    # Event payload (raw JSON from provider)
    payload = Column(JSONB, nullable=False)

    # Processing status
    processed = Column(Boolean, default=False, nullable=False, index=True)
    processed_at = Column(DateTime, nullable=True)
    processing_error = Column(Text, nullable=True)
    retry_count = Column(Integer, default=0, nullable=False)

    # Timestamps
    received_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    # Unique constraint: one event per provider
    __table_args__ = (UniqueConstraint("provider", "external_id", name="uq_provider_external_id"),)

    def __repr__(self) -> str:
        return f"<ExternalEvent(id={self.id}, provider={self.provider}, type={self.event_type}, external_id={self.external_id}, processed={self.processed})>"

    def mark_processed(self) -> None:
        """Mark this event as successfully processed."""
        self.processed = True
        self.processed_at = datetime.utcnow()
        self.processing_error = None

    def mark_failed(self, error_message: str) -> None:
        """
        Mark this event as failed processing.

        Args:
            error_message: Description of the error
        """
        self.processing_error = error_message
        self.retry_count += 1

    @property
    def is_processed(self) -> bool:
        """Check if this event has been processed."""
        return self.processed

    @property
    def should_retry(self, max_retries: int = 3) -> bool:
        """
        Check if this event should be retried.

        Args:
            max_retries: Maximum number of retry attempts

        Returns:
            True if not processed and retry count < max_retries
        """
        return not self.processed and self.retry_count < max_retries


# TODO (Part II): Implement webhook signature verification
# - HMAC-SHA256 verification for each provider
# - Provider-specific signature headers:
#   - Stripe: X-Stripe-Signature
#   - Plaid: Plaid-Verification
#   - Custom: X-Webhook-Signature
# - Reject events with invalid signatures
# - Example verification:
#   import hmac
#   import hashlib
#   expected = hmac.new(
#       webhook_secret.encode(),
#       payload.encode(),
#       hashlib.sha256
#   ).hexdigest()
#   is_valid = hmac.compare_digest(expected, received_signature)

# TODO (Part II): Implement replay attack prevention
# - Check timestamp in webhook payload
# - Reject events older than 5 minutes
# - Store processed event IDs in cache (Redis)
# - Example:
#   timestamp = payload.get("timestamp")
#   if time.time() - timestamp > 300:
#       raise ValueError("Webhook too old")

# TODO (Part II): Implement event processors
# - Create handler registry for each event type
# - Map event_type to processor function
# - Example:
#   EVENT_PROCESSORS = {
#       "payment.succeeded": process_payment_success,
#       "trade.executed": process_trade_execution,
#   }
#   processor = EVENT_PROCESSORS.get(event.event_type)
#   if processor:
#       processor(event)

# TODO (Part II): Implement automatic retry mechanism
# - Background job to retry failed events
# - Exponential backoff (1min, 5min, 30min)
# - Dead letter queue for permanently failed events
# - Alert on repeated failures

# TODO (Part II): Add webhook endpoint for each provider
# - POST /webhooks/stripe
# - POST /webhooks/plaid
# - POST /webhooks/binance
# - Verify signature, store event, process async

# TODO (Part II): Implement monitoring and alerting
# - Track webhook receive rate
# - Alert on signature verification failures
# - Monitor processing lag
# - Dashboard for failed events

# TODO (Part II): Add payload schema validation
# - Define Pydantic schemas for each event type
# - Validate payload before processing
# - Log validation errors
# - Example:
#   from pydantic import BaseModel
#   class StripePaymentEvent(BaseModel):
#       amount: int
#       currency: str
#       customer: str
#   event_data = StripePaymentEvent(**payload)

# TODO (Part II): Implement provider-specific integrations
# Stripe:
#   - Payment confirmations
#   - Refund notifications
#   - Customer updates
# Plaid:
#   - Bank account verification
#   - Transaction sync
#   - Balance updates
# Exchange APIs (Binance, Coinbase):
#   - Trade execution confirmations
#   - Deposit/withdrawal confirmations
#   - Price alert triggers
