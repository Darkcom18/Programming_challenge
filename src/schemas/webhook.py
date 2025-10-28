"""
Webhook schemas for external event processing

Schemas for receiving, validating, and processing webhooks
from external providers (payment processors, exchanges, etc.).
"""
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


# --- External Event Schemas ---


class ExternalEventBase(BaseModel):
    """Base schema for external events"""

    provider: str = Field(..., max_length=32, description="Provider name (e.g., 'stripe', 'plaid')")
    event_type: str = Field(..., max_length=50, description="Event type from provider")
    external_id: str = Field(..., max_length=128, description="Provider's event ID")
    payload: Dict[str, Any] = Field(..., description="Raw event payload from provider")


class ExternalEventCreate(ExternalEventBase):
    """Schema for creating external event record"""

    signature_verified: bool = Field(..., description="Whether signature was verified")


class ExternalEventResponse(ExternalEventBase):
    """External event response schema"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    signature_verified: bool
    processed: bool
    processed_at: Optional[datetime]
    processing_error: Optional[str]
    retry_count: int
    received_at: datetime


class ExternalEventListResponse(BaseModel):
    """Paginated list of external events"""

    total: int
    page: int
    page_size: int
    total_pages: int
    events: List[ExternalEventResponse]


# --- Webhook Verification Schemas ---


class WebhookSignature(BaseModel):
    """
    Webhook signature verification request.

    Used internally to validate webhook authenticity.
    """

    provider: str = Field(..., description="Provider name")
    signature_header: str = Field(..., description="Signature from HTTP header")
    payload: bytes = Field(..., description="Raw request body")
    timestamp: Optional[str] = Field(None, description="Timestamp from header (for replay protection)")


class WebhookVerificationResult(BaseModel):
    """Result of webhook signature verification"""

    verified: bool = Field(..., description="Whether signature is valid")
    error: Optional[str] = Field(None, description="Error message if verification failed")
    timestamp: Optional[datetime] = Field(None, description="Parsed timestamp from webhook")


# --- Provider-Specific Webhook Schemas ---


class StripeWebhookEvent(BaseModel):
    """
    Stripe webhook event schema.

    Matches Stripe's webhook event structure.
    """

    id: str = Field(..., description="Event ID (e.g., 'evt_...')")
    type: str = Field(..., description="Event type (e.g., 'payment_intent.succeeded')")
    data: Dict[str, Any] = Field(..., description="Event data")
    created: int = Field(..., description="Unix timestamp")

    # Stripe-specific fields
    livemode: bool = Field(..., description="Whether this is a live event")
    api_version: Optional[str] = Field(None, description="Stripe API version")


class PlaidWebhookEvent(BaseModel):
    """
    Plaid webhook event schema.

    For bank account verification and transaction sync.
    """

    webhook_type: str = Field(..., description="Webhook type (e.g., 'TRANSACTIONS')")
    webhook_code: str = Field(..., description="Webhook code (e.g., 'DEFAULT_UPDATE')")
    item_id: str = Field(..., description="Plaid item ID")

    # Optional fields depending on webhook type
    error: Optional[Dict[str, Any]] = None
    new_transactions: Optional[int] = None
    removed_transactions: Optional[List[str]] = None


class BinanceWebhookEvent(BaseModel):
    """
    Binance webhook event schema (User Data Stream).

    For trade execution and balance updates.
    """

    e: str = Field(..., alias="eventType", description="Event type")
    E: int = Field(..., alias="eventTime", description="Event time (ms)")
    s: Optional[str] = Field(None, alias="symbol", description="Trading pair")

    # Order-specific fields
    i: Optional[int] = Field(None, alias="orderId", description="Order ID")
    X: Optional[str] = Field(None, alias="orderStatus", description="Order status")
    x: Optional[str] = Field(None, alias="executionType", description="Execution type")


# --- Webhook Processing Schemas ---


class WebhookProcessingResult(BaseModel):
    """Result of webhook processing"""

    event_id: int = Field(..., description="ID of the external event record")
    processed: bool = Field(..., description="Whether processing succeeded")
    error: Optional[str] = Field(None, description="Error message if processing failed")
    retry_scheduled: bool = Field(False, description="Whether retry was scheduled")
    created_resources: List[Dict[str, Any]] = Field(
        default_factory=list, description="Resources created during processing"
    )


class WebhookRetryRequest(BaseModel):
    """Request to manually retry failed webhook"""

    event_id: int = Field(..., description="ID of the failed event")
    force: bool = Field(False, description="Force retry even if max retries exceeded")


class WebhookRetryResponse(BaseModel):
    """Response to webhook retry request"""

    event_id: int
    retry_count: int
    result: WebhookProcessingResult


# --- Webhook Configuration Schemas ---


class WebhookEndpointConfig(BaseModel):
    """
    Configuration for a webhook endpoint.

    Stores secrets and settings for each provider.
    """

    provider: str = Field(..., description="Provider name")
    endpoint_url: str = Field(..., description="URL where webhooks are received")
    webhook_secret: str = Field(..., description="Secret for signature verification")

    # Verification settings
    verify_signature: bool = Field(True, description="Whether to verify signatures")
    signature_header: str = Field(..., description="Header containing signature")
    timestamp_header: Optional[str] = Field(None, description="Header containing timestamp")

    # Retry settings
    max_retries: int = Field(3, description="Maximum retry attempts for failed events")
    retry_delays: List[int] = Field(
        default=[60, 300, 1800], description="Retry delays in seconds (exponential backoff)"
    )

    # Status
    enabled: bool = Field(True, description="Whether this endpoint is active")


class WebhookStats(BaseModel):
    """
    Statistics for webhook processing.

    For monitoring and alerting.
    """

    provider: str
    total_received: int = Field(..., description="Total webhooks received")
    total_processed: int = Field(..., description="Successfully processed")
    total_failed: int = Field(..., description="Failed processing")
    pending_retry: int = Field(..., description="Awaiting retry")
    average_processing_time: float = Field(..., description="Average processing time (ms)")

    # Recent activity
    last_received: Optional[datetime] = Field(None, description="Last webhook received")
    last_processed: Optional[datetime] = Field(None, description="Last successful processing")
    last_error: Optional[str] = Field(None, description="Most recent error message")


# TODO (Part II): Implement webhook endpoints
# - POST /webhooks/stripe - Stripe webhook receiver
# - POST /webhooks/plaid - Plaid webhook receiver
# - POST /webhooks/binance - Binance webhook receiver
# - Each endpoint verifies signature and stores event

# TODO (Part II): Implement signature verification
# - HMAC-SHA256 for Stripe
# - JWT for Plaid
# - Custom signature for Binance
# - Timestamp validation for replay protection

# TODO (Part II): Implement event processors
# - Handler registry mapping event_type to processor
# - Stripe: payment confirmations, refunds
# - Plaid: bank account verification, transactions
# - Binance: trade executions, deposits

# TODO (Part II): Add webhook management UI
# - View webhook history
# - Manually retry failed events
# - View webhook statistics
# - Configure webhook endpoints

# TODO (Part II): Implement monitoring and alerting
# - Alert on signature verification failures
# - Monitor processing lag
# - Track failure rates per provider
# - Dashboard for webhook health
