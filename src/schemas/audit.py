"""
Audit log schemas for compliance and security monitoring

Schemas for querying and viewing audit logs.
"""
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field

from src.models.audit_log import AuditAction
from src.schemas.common import PaginatedResponse, PaginationParams


# --- Audit Log Schemas ---


class AuditLogBase(BaseModel):
    """Base audit log schema"""

    action: AuditAction = Field(..., description="Action that was performed")
    resource_type: Optional[str] = Field(None, description="Type of resource affected")
    resource_id: Optional[int] = Field(None, description="ID of affected resource")
    event_metadata: Optional[Dict[str, Any]] = Field(None, description="Additional context")


class AuditLogCreate(AuditLogBase):
    """
    Schema for creating audit log entries.

    Used internally by services and middleware.
    """

    user_id: Optional[int] = Field(None, description="User who performed the action")
    ip_address: Optional[str] = Field(None, description="Client IP address")
    user_agent: Optional[str] = Field(None, description="Client user agent")


class AuditLogResponse(AuditLogBase):
    """Audit log entry response"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: Optional[int]
    ip_address: Optional[str]
    user_agent: Optional[str]
    created_at: datetime

    # Optional: Include user email for admin view
    user_email: Optional[str] = None


class AuditLogDetail(AuditLogResponse):
    """
    Detailed audit log entry with additional context.

    Used for admin/compliance views.
    """

    # Parsed metadata for better display
    formatted_metadata: Optional[str] = Field(None, description="Human-readable metadata")

    # Risk assessment (future enhancement)
    risk_score: Optional[int] = Field(None, ge=0, le=100, description="Risk score (0-100)")


# --- Query Schemas ---


class AuditLogQueryParams(PaginationParams):
    """
    Query parameters for filtering audit logs.

    Supports filtering by user, action, resource, date range.
    """

    user_id: Optional[int] = Field(None, description="Filter by user ID")
    action: Optional[AuditAction] = Field(None, description="Filter by action type")
    resource_type: Optional[str] = Field(None, description="Filter by resource type")
    resource_id: Optional[int] = Field(None, description="Filter by resource ID")

    # Date range filters
    start_date: Optional[datetime] = Field(None, description="Start of date range")
    end_date: Optional[datetime] = Field(None, description="End of date range")

    # IP address filter
    ip_address: Optional[str] = Field(None, description="Filter by IP address")

    # Search in metadata (PostgreSQL JSONB query)
    metadata_search: Optional[str] = Field(None, description="Search term for metadata")


class AuditLogListResponse(BaseModel):
    """Paginated list of audit logs"""

    total: int
    page: int
    page_size: int
    total_pages: int
    logs: List[AuditLogResponse]


# --- Statistics Schemas ---


class AuditLogStats(BaseModel):
    """
    Audit log statistics for monitoring.

    Provides overview of activity patterns.
    """

    total_events: int = Field(..., description="Total number of events")
    unique_users: int = Field(..., description="Number of unique users")
    time_range: str = Field(..., description="Time range (e.g., 'Last 24 hours')")

    # Events by action type
    events_by_action: Dict[str, int] = Field(..., description="Count of events per action type")

    # Top users by activity
    top_users: List[Dict[str, Any]] = Field(..., description="Most active users")

    # Recent critical events
    recent_critical: List[AuditLogResponse] = Field(..., description="Recent high-risk events")


class AuditActionCategory(BaseModel):
    """
    Categorized audit actions for UI display.

    Groups actions by domain for easier filtering.
    """

    category: str = Field(..., description="Category name (e.g., 'Authentication', 'Trading')")
    actions: List[AuditAction] = Field(..., description="Actions in this category")
    count: int = Field(..., description="Number of events in this category")


# --- Export Schemas ---


class AuditLogExportRequest(BaseModel):
    """
    Request to export audit logs.

    For compliance reporting and data export.
    """

    format: str = Field("csv", description="Export format (csv, json, pdf)")
    filters: AuditLogQueryParams = Field(..., description="Filters to apply")
    include_metadata: bool = Field(True, description="Include metadata in export")


class AuditLogExportResponse(BaseModel):
    """Response for audit log export"""

    export_id: str = Field(..., description="ID for tracking export job")
    status: str = Field(..., description="Export status (pending, completed, failed)")
    download_url: Optional[str] = Field(None, description="URL to download export file")
    expires_at: datetime = Field(..., description="When download link expires")


# --- Alert Schemas ---


class AuditAlertRule(BaseModel):
    """
    Rule for alerting on suspicious audit events.

    Part of security monitoring system.
    """

    id: int
    name: str = Field(..., description="Alert rule name")
    description: str = Field(..., description="What this rule detects")

    # Trigger conditions
    action: Optional[AuditAction] = Field(None, description="Trigger on this action")
    threshold: Optional[int] = Field(None, description="Alert after N occurrences")
    time_window: Optional[int] = Field(None, description="Time window in minutes")

    # Alert settings
    enabled: bool = Field(True, description="Whether this rule is active")
    severity: str = Field(..., description="Alert severity (low, medium, high, critical)")


class AuditAlert(BaseModel):
    """
    Alert triggered by audit log pattern.

    Sent to monitoring/security team.
    """

    id: int
    rule_id: int
    rule_name: str
    severity: str

    # Trigger details
    triggered_at: datetime
    event_count: int = Field(..., description="Number of events that triggered this alert")
    affected_user_id: Optional[int]
    affected_user_email: Optional[str]

    # Related events
    sample_events: List[AuditLogResponse] = Field(..., description="Sample events that triggered alert")

    # Status
    acknowledged: bool = Field(False, description="Whether alert has been acknowledged")
    acknowledged_by: Optional[int] = None
    acknowledged_at: Optional[datetime] = None


# TODO (Part II): Implement audit log API endpoints
# - GET /audit-logs - List with filtering
# - GET /audit-logs/{id} - Get specific log
# - GET /audit-logs/stats - Get statistics
# - POST /audit-logs/export - Export to CSV/JSON

# TODO (Part II): Add real-time monitoring
# - WebSocket endpoint for live audit stream
# - Server-sent events for critical alerts
# - Integration with monitoring tools (Datadog, Splunk)

# TODO (Part II): Implement alerting rules
# - Define rules for suspicious patterns
# - Multiple failed logins
# - Large withdrawals
# - Unusual trading activity
# - Send alerts via email/Slack/PagerDuty

# TODO (Part II): Add compliance reports
# - Generate monthly audit reports
# - Track user actions for regulatory requirements
# - Support for data retention policies
# - GDPR/SOC2 compliance exports
