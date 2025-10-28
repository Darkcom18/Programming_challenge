"""
Audit Log Model

Immutable audit trail for all user actions and system events.
Supports compliance, security investigations, and debugging.

Example Usage:
    # Log user login:
    audit_log = AuditLog(
        user_id=user.id,
        action=AuditAction.USER_LOGIN,
        resource_type="user",
        resource_id=user.id,
        ip_address=request.client.host,
        user_agent=request.headers.get("user-agent"),
        metadata={"login_method": "password", "mfa_used": True}
    )

    # Log order placement:
    audit_log = AuditLog(
        user_id=user.id,
        action=AuditAction.ORDER_CREATED,
        resource_type="order",
        resource_id=order.id,
        ip_address=request.client.host,
        metadata={
            "instrument": "AAPL",
            "side": "BUY",
            "quantity": 10,
            "price": 150.25
        }
    )
"""
from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional

from sqlalchemy import Column, DateTime, Enum as SQLEnum, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship

from src.core.database import Base


class AuditAction(str, Enum):
    """
    Enumeration of all auditable actions.

    Categorized by domain for easier filtering and analysis.
    """

    # Authentication actions
    USER_REGISTER = "USER_REGISTER"
    USER_LOGIN = "USER_LOGIN"
    USER_LOGOUT = "USER_LOGOUT"
    USER_LOGIN_FAILED = "USER_LOGIN_FAILED"
    USER_PASSWORD_CHANGED = "USER_PASSWORD_CHANGED"
    USER_PASSWORD_RESET_REQUESTED = "USER_PASSWORD_RESET_REQUESTED"

    # MFA actions
    MFA_ENABLED = "MFA_ENABLED"
    MFA_DISABLED = "MFA_DISABLED"
    MFA_VERIFIED = "MFA_VERIFIED"
    MFA_VERIFICATION_FAILED = "MFA_VERIFICATION_FAILED"
    MFA_BACKUP_CODE_USED = "MFA_BACKUP_CODE_USED"

    # Bank account actions
    BANK_ACCOUNT_LINKED = "BANK_ACCOUNT_LINKED"
    BANK_ACCOUNT_UNLINKED = "BANK_ACCOUNT_UNLINKED"
    BANK_ACCOUNT_VERIFIED = "BANK_ACCOUNT_VERIFIED"

    # Transaction actions
    DEPOSIT_INITIATED = "DEPOSIT_INITIATED"
    DEPOSIT_COMPLETED = "DEPOSIT_COMPLETED"
    DEPOSIT_FAILED = "DEPOSIT_FAILED"
    WITHDRAWAL_INITIATED = "WITHDRAWAL_INITIATED"
    WITHDRAWAL_COMPLETED = "WITHDRAWAL_COMPLETED"
    WITHDRAWAL_FAILED = "WITHDRAWAL_FAILED"

    # Trading actions
    ORDER_CREATED = "ORDER_CREATED"
    ORDER_EXECUTED = "ORDER_EXECUTED"
    ORDER_CANCELLED = "ORDER_CANCELLED"
    ORDER_FAILED = "ORDER_FAILED"

    # Position actions
    POSITION_OPENED = "POSITION_OPENED"
    POSITION_INCREASED = "POSITION_INCREASED"
    POSITION_DECREASED = "POSITION_DECREASED"
    POSITION_CLOSED = "POSITION_CLOSED"

    # Admin actions
    USER_SUSPENDED = "USER_SUSPENDED"
    USER_REACTIVATED = "USER_REACTIVATED"
    INSTRUMENT_DISABLED = "INSTRUMENT_DISABLED"
    INSTRUMENT_ENABLED = "INSTRUMENT_ENABLED"

    # System actions
    WEBHOOK_RECEIVED = "WEBHOOK_RECEIVED"
    WEBHOOK_PROCESSED = "WEBHOOK_PROCESSED"
    WEBHOOK_FAILED = "WEBHOOK_FAILED"
    API_ERROR = "API_ERROR"


class AuditLog(Base):
    """
    Immutable audit log entry.

    Records all significant user actions and system events with
    contextual information for compliance, security, and debugging.

    Attributes:
        id: Primary key
        user_id: User who performed the action (nullable for system actions)
        action: Type of action performed (from AuditAction enum)
        resource_type: Type of resource affected (e.g., "order", "user")
        resource_id: ID of the affected resource
        ip_address: Client IP address (IPv4 or IPv6)
        user_agent: Client user agent string
        event_metadata: Additional context as JSON (flexible schema)
        created_at: When the action occurred

    Relationships:
        user: The user who performed the action (if applicable)

    Design Notes:
        - Records are IMMUTABLE (no updates or deletes)
        - Use database-level constraints to prevent modifications
        - JSONB metadata allows flexible schema evolution
        - Indexed on user_id, action, created_at for query performance
    """

    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)

    # User who performed the action (nullable for system actions)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)

    # Action type
    action = Column(SQLEnum(AuditAction), nullable=False, index=True)

    # Resource information
    resource_type = Column(String(50), nullable=True, index=True)  # e.g., "order", "user"
    resource_id = Column(Integer, nullable=True)

    # Request context
    ip_address = Column(String(45), nullable=True)  # IPv6 max length is 45
    user_agent = Column(Text, nullable=True)

    # Additional metadata (flexible JSON)
    # Note: Using 'event_metadata' instead of 'metadata' (reserved by SQLAlchemy)
    event_metadata = Column(JSONB, nullable=True)

    # Timestamp (immutable)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    # Relationships
    user = relationship("User", back_populates="audit_logs")

    def __repr__(self) -> str:
        return f"<AuditLog(id={self.id}, user_id={self.user_id}, action={self.action}, resource={self.resource_type}:{self.resource_id})>"

    @classmethod
    def log(
        cls,
        action: AuditAction,
        user_id: Optional[int] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[int] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        event_metadata: Optional[Dict[str, Any]] = None,
    ) -> "AuditLog":
        """
        Factory method to create audit log entry.

        Args:
            action: The action being audited
            user_id: ID of the user performing the action
            resource_type: Type of resource being acted upon
            resource_id: ID of the resource
            ip_address: Client IP address
            user_agent: Client user agent
            event_metadata: Additional context as dictionary

        Returns:
            New AuditLog instance (not yet committed)

        Example:
            log = AuditLog.log(
                action=AuditAction.ORDER_CREATED,
                user_id=123,
                resource_type="order",
                resource_id=456,
                ip_address="192.168.1.1",
                event_metadata={"symbol": "AAPL", "quantity": 10}
            )
            db.add(log)
            db.commit()
        """
        return cls(
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            ip_address=ip_address,
            user_agent=user_agent,
            event_metadata=event_metadata or {},
        )


# TODO (Part II): Implement automatic audit logging middleware
# - Automatically log all API requests/responses
# - Extract user_id, IP, user agent from request context
# - Log request body (sanitize sensitive fields)
# - Integrate with FastAPI dependencies

# TODO (Part II): Add database-level immutability
# - Create PostgreSQL trigger to prevent UPDATE/DELETE
# - Example:
#   CREATE TRIGGER prevent_audit_log_changes
#   BEFORE UPDATE OR DELETE ON audit_logs
#   FOR EACH ROW EXECUTE FUNCTION prevent_changes();

# TODO (Part II): Implement log retention policy
# - Archive old logs to cold storage (S3, etc.)
# - Configurable retention period (e.g., 7 years for compliance)
# - Periodic cleanup job for old records
# - Maintain indices for performance

# TODO (Part II): Add search and filtering API
# - Query logs by user, action, date range
# - Support full-text search on metadata
# - Export logs for compliance audits
# - Implement pagination for large result sets

# TODO (Part II): Integrate with monitoring/alerting
# - Send critical actions to SIEM (Splunk, DataDog)
# - Alert on suspicious patterns:
#   - Multiple failed login attempts
#   - Large withdrawals
#   - Trading unusual volumes
# - Real-time anomaly detection

# TODO (Part II): Add PII data handling
# - Identify and tag PII in metadata
# - Implement data masking for non-admin users
# - Support GDPR data deletion requests
# - Encrypt sensitive metadata fields
