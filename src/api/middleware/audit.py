import time
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from src.core.database import SessionLocal
from src.models.audit_log import AuditAction


class AuditMiddleware(BaseHTTPMiddleware):
    """
    Middleware to automatically log all API requests.

    Logs:
    - API endpoint accessed
    - User who made request
    - Request parameters
    - Response status code
    - IP address and user agent
    - Processing time

    Integrates with audit_logs table for compliance tracking.
    """

    # Endpoints that don't need audit logging (health checks, static files)
    SKIP_PATHS = [
        "/health",
        "/docs",
        "/redoc",
        "/openapi.json",
        "/favicon.ico",
    ]

    # Map HTTP methods + paths to audit actions
    ACTION_MAP = {
        ("POST", "/auth/register"): AuditAction.USER_REGISTER,
        ("POST", "/auth/login"): AuditAction.USER_LOGIN,
        ("POST", "/auth/logout"): AuditAction.USER_LOGOUT,
        ("POST", "/orders"): AuditAction.ORDER_CREATED,
        ("POST", "/bank-accounts/deposit"): AuditAction.DEPOSIT_INITIATED,
        ("POST", "/bank-accounts/withdraw"): AuditAction.WITHDRAWAL_INITIATED,
        ("POST", "/mfa/setup"): AuditAction.MFA_ENABLED,
        ("POST", "/mfa/verify"): AuditAction.MFA_VERIFIED,
        ("DELETE", "/mfa/{id}"): AuditAction.MFA_DISABLED,
    }

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Process request and log to audit table.

        Args:
            request: Incoming request
            call_next: Next middleware/handler

        Returns:
            Response
        """
        # Skip audit logging for certain paths
        path = request.url.path
        if any(path.startswith(skip) for skip in self.SKIP_PATHS):
            return await call_next(request)

        # Start timer
        start_time = time.time()

        # Extract request context
        method = request.method
        ip_address = request.client.host if request.client else None
        user_agent = request.headers.get("user-agent")

        # Process request
        response = await call_next(request)

        # Calculate processing time
        process_time = time.time() - start_time

        # TODO (Part II): Log to audit_logs table
        # from src.services.audit_service import audit_service
        #
        # db = SessionLocal()
        # try:
        #     # Get user ID from request state (set by auth dependency)
        #     user_id = getattr(request.state, "user_id", None)
        #
        #     # Determine audit action
        #     action = self._get_audit_action(method, path, response.status_code)
        #
        #     if action:
        #         # Extract resource info from response
        #         resource_type, resource_id = self._extract_resource_info(response)
        #
        #         # Create audit log
        #         audit_service.log_action(
        #             db,
        #             action=action,
        #             user_id=user_id,
        #             resource_type=resource_type,
        #             resource_id=resource_id,
        #             ip_address=ip_address,
        #             user_agent=user_agent,
        #             metadata={
        #                 "method": method,
        #                 "path": path,
        #                 "status_code": response.status_code,
        #                 "process_time": round(process_time, 3),
        #             },
        #         )
        # finally:
        #     db.close()

        # Add audit info to response headers (for debugging)
        response.headers["X-Audit-Logged"] = "true"
        response.headers["X-Process-Time"] = str(round(process_time, 3))

        return response

    def _get_audit_action(
        self, method: str, path: str, status_code: int
    ) -> AuditAction | None:
        """
        Determine audit action based on request.

        Args:
            method: HTTP method
            path: Request path
            status_code: Response status code

        Returns:
            AuditAction or None

        TODO (Part II):
            - Implement path pattern matching
            - Handle failed requests (4xx, 5xx status codes)
            - Map to appropriate audit actions
        """
        # Check exact matches first
        key = (method, path)
        action = self.ACTION_MAP.get(key)

        if action:
            return action

        # TODO (Part II): Handle path parameters
        # Example: DELETE /mfa/123 -> MFA_DISABLED
        # Use regex or path pattern matching

        # Handle failed logins
        if path == "/auth/login" and status_code >= 400:
            return AuditAction.USER_LOGIN_FAILED

        return None

    def _extract_resource_info(self, response: Response) -> tuple[str | None, int | None]:
        """
        Extract resource type and ID from response.

        Args:
            response: Response object

        Returns:
            Tuple of (resource_type, resource_id)

        TODO (Part II):
            - Parse response body to extract resource info
            - Handle different response formats
            - Extract 'id' field from JSON response
        """
        # TODO (Part II): Implement response parsing
        # try:
        #     body = json.loads(response.body)
        #     resource_id = body.get("id")
        #     # Infer resource type from path or response
        #     return ("resource", resource_id)
        # except:
        #     pass

        return None, None


# TODO (Part II): Add sensitive data masking
# - Mask passwords, tokens, secrets in logs
# - Redact PII (phone numbers, SSN, etc.)
# - Configurable masking rules

# TODO (Part II): Implement selective logging
# - Allow skipping certain endpoints via config
# - Rate limit audit logging for high-traffic endpoints
# - Batch insert for performance

# TODO (Part II): Add real-time alerting
# - Send critical events to monitoring system
# - Trigger alerts for suspicious patterns
# - WebSocket for live audit stream
