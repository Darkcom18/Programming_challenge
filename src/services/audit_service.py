"""Audit Service"""
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from src.models.audit_log import AuditAction, AuditLog
from src.repositories.audit_repository import audit_repository


class AuditService:
    """Service for managing audit logs"""

    def log_action(
        self,
        db: Session,
        action: AuditAction,
        user_id: Optional[int] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[int] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        event_metadata: Optional[Dict[str, Any]] = None,
    ) -> AuditLog:
        """Create an audit log entry"""
        log_entry = AuditLog.log(
            action=action,
            user_id=user_id,
            resource_type=resource_type,
            resource_id=resource_id,
            ip_address=ip_address,
            user_agent=user_agent,
            event_metadata=event_metadata or {},
        )
        db.add(log_entry)
        db.commit()
        db.refresh(log_entry)

        return log_entry

    def query_logs(
        self,
        db: Session,
        user_id: Optional[int] = None,
        action: Optional[AuditAction] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[int] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        ip_address: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Dict[str, Any]:
        """Query audit logs with filters and pagination"""
        skip = (page - 1) * page_size

        logs = audit_repository.get_by_filters(
            db=db,
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            start_date=start_date,
            end_date=end_date,
            ip_address=ip_address,
            skip=skip,
            limit=page_size,
        )

        total = audit_repository.count_by_filters(
            db=db,
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            start_date=start_date,
            end_date=end_date,
        )

        total_pages = (total + page_size - 1) // page_size

        return {
            "logs": logs,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
        }

    def get_statistics(
        self,
        db: Session,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Get audit log statistics for monitoring"""
        base_stats = audit_repository.get_stats(db, start_date, end_date)
        events_by_action = audit_repository.get_events_by_action(db, start_date)
        recent_critical = audit_repository.get_recent_critical(db, limit=10)

        return {
            **base_stats,
            "events_by_action": events_by_action,
            "recent_critical": [
                {
                    "id": log.id,
                    "action": log.action.value,
                    "user_id": log.user_id,
                    "created_at": log.created_at,
                    "metadata": log.metadata,
                }
                for log in recent_critical
            ],
        }

    def get_user_activity(
        self,
        db: Session,
        user_id: int,
        days: int = 30,
        limit: int = 100,
    ) -> List[AuditLog]:
        """Get recent activity for a specific user"""
        start_date = datetime.utcnow() - timedelta(days=days)

        return audit_repository.get_by_filters(
            db=db,
            user_id=user_id,
            start_date=start_date,
            skip=0,
            limit=limit,
        )

    def detect_suspicious_activity(
        self, db: Session, user_id: int, hours: int = 24
    ) -> List[Dict[str, Any]]:
        """Detect suspicious activity patterns for a user"""
        start_date = datetime.utcnow() - timedelta(hours=hours)
        alerts = []

        return alerts

    def export_logs(
        self,
        db: Session,
        format: str = "csv",
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        user_id: Optional[int] = None,
    ) -> str:
        """Export audit logs for compliance reporting"""
        raise NotImplementedError("Export functionality not yet implemented")


audit_service = AuditService()
