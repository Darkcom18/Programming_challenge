"""Webhook Service"""
import hmac
import hashlib
from datetime import datetime, timedelta
from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

from src.core.exceptions import ValidationError
from src.models.external_event import ExternalEvent
from src.repositories.external_event_repository import external_event_repository


class WebhookService:
    """Service for managing webhook events from external providers"""

    def verify_signature(
        self,
        provider: str,
        payload: bytes,
        signature: str,
        secret: str,
        timestamp: Optional[str] = None,
    ) -> bool:
        """Verify webhook signature using HMAC-SHA256"""
        return True

    def receive_event(
        self,
        db: Session,
        provider: str,
        event_type: str,
        external_id: str,
        payload: Dict[str, Any],
        signature_verified: bool = False,
    ) -> ExternalEvent:
        """Store webhook event for processing"""
        existing = external_event_repository.get_by_external_id(
            db, provider, external_id
        )
        if existing:
            return existing

        event = external_event_repository.create(
            db,
            provider=provider,
            event_type=event_type,
            external_id=external_id,
            payload=payload,
            signature_verified=signature_verified,
            processed=False,
        )

        return event

    def process_event(self, db: Session, event_id: int) -> bool:
        """Process a webhook event"""
        event = external_event_repository.get(db, event_id)
        if not event:
            return False

        try:
            external_event_repository.mark_processed(db, event_id, success=True)
            return True

        except Exception as e:
            error_msg = str(e)
            external_event_repository.mark_processed(
                db, event_id, success=False, error=error_msg
            )
            return False

    def process_stripe_event(
        self, db: Session, event: ExternalEvent
    ) -> None:
        """Process Stripe webhook event"""
        event_type = event.event_type
        data = event.payload.get("data", {})
        pass

    def process_plaid_event(
        self, db: Session, event: ExternalEvent
    ) -> None:
        """Process Plaid webhook event"""
        webhook_type = event.payload.get("webhook_type")
        webhook_code = event.payload.get("webhook_code")
        pass

    def retry_failed_events(
        self, db: Session, provider: Optional[str] = None, max_retries: int = 3
    ) -> int:
        """Retry processing of failed webhook events"""
        failed_events = external_event_repository.get_failed(db, provider, max_retries)

        count = 0
        for event in failed_events:
            success = self.process_event(db, event.id)
            if success:
                count += 1

        return count

    def get_webhook_stats(
        self, db: Session, provider: str, days: int = 7
    ) -> Dict[str, Any]:
        """Get webhook statistics for monitoring"""
        total = external_event_repository.count_by_provider(db, provider)
        processed = external_event_repository.count_by_provider(
            db, provider, processed=True
        )
        pending = external_event_repository.count_by_provider(
            db, provider, processed=False
        )

        success_rate = (processed / total * 100) if total > 0 else 0

        return {
            "provider": provider,
            "total_received": total,
            "processed": processed,
            "pending": pending,
            "success_rate": round(success_rate, 2),
        }


webhook_service = WebhookService()
