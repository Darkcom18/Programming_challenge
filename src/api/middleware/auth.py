"""
Authentication middleware (optional)
"""
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware


class AuthMiddleware(BaseHTTPMiddleware):
    """
    Optional authentication middleware

    This can be used for additional auth checks, rate limiting,
    or other authentication-related concerns.

    Note: Currently, authentication is handled via dependencies (get_current_user).
    This middleware is a placeholder for future enhancements.
    """

    async def dispatch(self, request: Request, call_next):
        # Placeholder for future auth enhancements
        # Examples:
        # - Rate limiting per user
        # - IP whitelisting
        # - Additional security headers
        # - Session management

        response = await call_next(request)
        return response
