"""
External Event Repository

Data access layer for webhook event storage and processing.
"""
from typing import List, Optional

from sqlalchemy.orm import Session

from src.models.external_event import ExternalEvent
from src.repositories.base import BaseRepository


class ExternalEventRepository(BaseRepository[ExternalEvent]):
    """Repository for external event (webhook) operations"""

    def __init__(self):
        super().__init__(ExternalEvent)

    def get_by_external_id(
        self, db: Session, provider: str, external_id: str
    ) -> Optional[ExternalEvent]:
        """
        Get event by provider and external ID.

        Used for idempotent webhook processing.

        Args:
            db: Database session
            provider: Provider name (e.g., "stripe", "plaid")
            external_id: Provider's event ID

        Returns:
            ExternalEvent if found, None otherwise

        Example:
            event = repo.get_by_external_id(db, "stripe", "evt_1234567890")
            if event:
                # Event already received, return cached result
                return event.result
        """
        return (
            db.query(self.model)
            .filter(
                self.model.provider == provider, self.model.external_id == external_id
            )
            .first()
        )

    def get_unprocessed(
        self, db: Session, provider: Optional[str] = None, limit: int = 100
    ) -> List[ExternalEvent]:
        """
        Get unprocessed events for retry.

        Args:
            db: Database session
            provider: Filter by provider (optional)
            limit: Maximum number of events to return

        Returns:
            List of unprocessed events

        Example:
            # Background job to process webhooks
            pending = repo.get_unprocessed(db, provider="stripe", limit=50)
            for event in pending:
                process_webhook(event)
        """
        query = db.query(self.model).filter(self.model.processed == False)

        if provider:
            query = query.filter(self.model.provider == provider)

        return query.order_by(self.model.received_at.asc()).limit(limit).all()

    def get_failed(
        self, db: Session, provider: Optional[str] = None, max_retries: int = 3
    ) -> List[ExternalEvent]:
        """
        Get failed events that should be retried.

        Args:
            db: Database session
            provider: Filter by provider (optional)
            max_retries: Maximum retry count to consider

        Returns:
            List of failed events eligible for retry

        Example:
            failed = repo.get_failed(db, max_retries=3)
            for event in failed:
                if event.should_retry:
                    retry_webhook_processing(event)
        """
        query = (
            db.query(self.model)
            .filter(
                self.model.processed == False,
                self.model.retry_count < max_retries,
                self.model.processing_error.isnot(None),
            )
        )

        if provider:
            query = query.filter(self.model.provider == provider)

        return query.order_by(self.model.retry_count.asc()).all()

    def mark_processed(
        self, db: Session, event_id: int, success: bool = True, error: Optional[str] = None
    ) -> Optional[ExternalEvent]:
        """
        Mark event as processed or failed.

        Args:
            db: Database session
            event_id: Event ID
            success: Whether processing succeeded
            error: Error message if failed

        Returns:
            Updated event or None

        Example:
            try:
                process_event(event)
                repo.mark_processed(db, event.id, success=True)
            except Exception as e:
                repo.mark_processed(db, event.id, success=False, error=str(e))
        """
        event = self.get(db, event_id)
        if not event:
            return None

        if success:
            event.mark_processed()
        else:
            event.mark_failed(error or "Unknown error")

        db.commit()
        db.refresh(event)
        return event

    def get_by_provider(
        self, db: Session, provider: str, skip: int = 0, limit: int = 100
    ) -> List[ExternalEvent]:
        """
        Get events for a specific provider.

        Args:
            db: Database session
            provider: Provider name
            skip: Number of records to skip
            limit: Maximum number of records

        Returns:
            List of events

        Example:
            stripe_events = repo.get_by_provider(db, "stripe", skip=0, limit=50)
        """
        return (
            db.query(self.model)
            .filter(self.model.provider == provider)
            .order_by(self.model.received_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def count_by_provider(
        self, db: Session, provider: str, processed: Optional[bool] = None
    ) -> int:
        """
        Count events for a provider.

        Args:
            db: Database session
            provider: Provider name
            processed: Filter by processed status (optional)

        Returns:
            Count of events

        Example:
            pending_count = repo.count_by_provider(db, "stripe", processed=False)
            total_count = repo.count_by_provider(db, "stripe")
        """
        query = db.query(self.model).filter(self.model.provider == provider)

        if processed is not None:
            query = query.filter(self.model.processed == processed)

        return query.count()


# Global repository instance
external_event_repository = ExternalEventRepository()


# TODO (Part II): Add webhook statistics
# - Processing success/failure rates per provider
# - Average processing time
# - Retry patterns
# - Alert on high failure rates

# TODO (Part II): Implement cleanup
# - Archive old processed events
# - Delete successfully processed events after retention period
# - Keep failed events for debugging

# TODO (Part II): Add event replay capability
# - Manually replay failed events
# - Bulk replay for specific time range
# - Track replay attempts separately
