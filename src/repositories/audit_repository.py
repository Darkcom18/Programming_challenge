"""
Audit Log Repository

Data access layer for audit log querying and statistics.
"""
from datetime import datetime
from typing import Dict, List, Optional, Any

from sqlalchemy import func
from sqlalchemy.orm import Session

from src.models.audit_log import AuditAction, AuditLog
from src.repositories.base import BaseRepository


class AuditLogRepository(BaseRepository[AuditLog]):
    """Repository for audit log operations"""

    def __init__(self):
        super().__init__(AuditLog)

    def get_by_filters(
        self,
        db: Session,
        user_id: Optional[int] = None,
        action: Optional[AuditAction] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[int] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        ip_address: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[AuditLog]:
        """
        Query audit logs with multiple filters.

        Args:
            db: Database session
            user_id: Filter by user ID
            action: Filter by action type
            resource_type: Filter by resource type
            resource_id: Filter by resource ID
            start_date: Filter by start date
            end_date: Filter by end date
            ip_address: Filter by IP address
            skip: Number of records to skip (pagination)
            limit: Maximum number of records to return

        Returns:
            List of matching audit logs

        Example:
            # Get all failed login attempts in the last 24 hours
            logs = repo.get_by_filters(
                db,
                action=AuditAction.USER_LOGIN_FAILED,
                start_date=datetime.utcnow() - timedelta(hours=24)
            )
        """
        query = db.query(self.model)

        # Apply filters
        if user_id is not None:
            query = query.filter(self.model.user_id == user_id)
        if action is not None:
            query = query.filter(self.model.action == action)
        if resource_type is not None:
            query = query.filter(self.model.resource_type == resource_type)
        if resource_id is not None:
            query = query.filter(self.model.resource_id == resource_id)
        if start_date is not None:
            query = query.filter(self.model.created_at >= start_date)
        if end_date is not None:
            query = query.filter(self.model.created_at <= end_date)
        if ip_address is not None:
            query = query.filter(self.model.ip_address == ip_address)

        # Order by most recent first
        query = query.order_by(self.model.created_at.desc())

        # Pagination
        return query.offset(skip).limit(limit).all()

    def count_by_filters(
        self,
        db: Session,
        user_id: Optional[int] = None,
        action: Optional[AuditAction] = None,
        resource_type: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> int:
        """
        Count audit logs matching filters.

        Args:
            db: Database session
            user_id: Filter by user ID
            action: Filter by action type
            resource_type: Filter by resource type
            start_date: Filter by start date
            end_date: Filter by end date

        Returns:
            Count of matching logs

        Example:
            total = repo.count_by_filters(
                db,
                user_id=123,
                start_date=datetime.utcnow() - timedelta(days=7)
            )
        """
        query = db.query(self.model)

        if user_id is not None:
            query = query.filter(self.model.user_id == user_id)
        if action is not None:
            query = query.filter(self.model.action == action)
        if resource_type is not None:
            query = query.filter(self.model.resource_type == resource_type)
        if start_date is not None:
            query = query.filter(self.model.created_at >= start_date)
        if end_date is not None:
            query = query.filter(self.model.created_at <= end_date)

        return query.count()

    def get_stats(
        self,
        db: Session,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """
        Get audit log statistics for a time range.

        Args:
            db: Database session
            start_date: Start of time range
            end_date: End of time range

        Returns:
            Dictionary with statistics

        Example:
            stats = repo.get_stats(db, start_date=datetime.utcnow() - timedelta(days=7))
            print(f"Total events: {stats['total_events']}")
            print(f"Unique users: {stats['unique_users']}")
        """
        query = db.query(self.model)

        if start_date is not None:
            query = query.filter(self.model.created_at >= start_date)
        if end_date is not None:
            query = query.filter(self.model.created_at <= end_date)

        # TODO (Part II): Implement comprehensive statistics
        # - Events by action type
        # - Events by user
        # - Events by resource type
        # - Timeline aggregations

        total_events = query.count()
        unique_users = query.distinct(self.model.user_id).count()

        return {
            "total_events": total_events,
            "unique_users": unique_users,
            "start_date": start_date,
            "end_date": end_date,
        }

    def get_events_by_action(
        self, db: Session, start_date: Optional[datetime] = None
    ) -> Dict[str, int]:
        """
        Get count of events grouped by action type.

        Args:
            db: Database session
            start_date: Filter events after this date

        Returns:
            Dictionary mapping action to count

        Example:
            counts = repo.get_events_by_action(db, start_date=datetime.utcnow() - timedelta(days=1))
            for action, count in counts.items():
                print(f"{action}: {count}")
        """
        query = db.query(self.model.action, func.count(self.model.id))

        if start_date is not None:
            query = query.filter(self.model.created_at >= start_date)

        results = query.group_by(self.model.action).all()

        return {str(action): count for action, count in results}

    def get_recent_critical(
        self, db: Session, limit: int = 10
    ) -> List[AuditLog]:
        """
        Get recent critical audit events.

        Critical events include failed logins, MFA failures, large withdrawals.

        Args:
            db: Database session
            limit: Maximum number of events to return

        Returns:
            List of recent critical events

        Example:
            critical = repo.get_recent_critical(db, limit=20)
            for event in critical:
                send_alert(event)
        """
        critical_actions = [
            AuditAction.USER_LOGIN_FAILED,
            AuditAction.MFA_VERIFICATION_FAILED,
            AuditAction.USER_SUSPENDED,
            AuditAction.WITHDRAWAL_FAILED,
        ]

        return (
            db.query(self.model)
            .filter(self.model.action.in_(critical_actions))
            .order_by(self.model.created_at.desc())
            .limit(limit)
            .all()
        )


# Global repository instance
audit_repository = AuditLogRepository()


# TODO (Part II): Add full-text search on metadata
# - Use PostgreSQL JSONB operators
# - Enable GIN index on metadata column
# - Example: WHERE metadata @> '{"error": "timeout"}'

# TODO (Part II): Implement data retention policy
# - Archive old logs to cold storage
# - Delete logs older than retention period
# - Maintain compliance with regulations

# TODO (Part II): Add aggregation queries
# - Time-series data (events per hour/day)
# - Top users by activity
# - Resource access patterns
# - Anomaly detection queries
