"""
Idempotency Middleware

Automatically handles idempotency keys from request headers.
Prevents duplicate operations for retried requests.
"""
import json
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from src.core.database import SessionLocal


class IdempotencyMiddleware(BaseHTTPMiddleware):
    """
    Middleware to handle idempotency keys.

    Extracts X-Idempotency-Key header and checks for duplicate requests.
    If duplicate, returns cached result. Otherwise, proceeds with request.

    Applies to:
    - POST /orders (order creation)
    - POST /bank-accounts/deposit
    - POST /bank-accounts/withdraw
    """

    # Endpoints that support idempotency
    IDEMPOTENT_ENDPOINTS = {
        "/orders": "order",
        "/bank-accounts/deposit": "deposit",
        "/bank-accounts/withdraw": "withdrawal",
    }

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Process request with idempotency checking.

        Args:
            request: Incoming request
            call_next: Next middleware/handler

        Returns:
            Response (cached or new)
        """
        # Only process POST requests to idempotent endpoints
        if request.method != "POST":
            return await call_next(request)

        # Check if this endpoint supports idempotency
        path = request.url.path
        scope = None
        for endpoint, endpoint_scope in self.IDEMPOTENT_ENDPOINTS.items():
            if path.startswith(endpoint):
                scope = endpoint_scope
                break

        if not scope:
            # Endpoint doesn't support idempotency
            return await call_next(request)

        # Get idempotency key from header
        idempotency_key = request.headers.get("X-Idempotency-Key")
        if not idempotency_key:
            # No idempotency key provided, proceed normally
            return await call_next(request)

        # TODO (Part II): Implement idempotency checking
        # from src.services.idempotency_service import idempotency_service
        # from src.api.dependencies import get_current_user
        #
        # db = SessionLocal()
        # try:
        #     # Get current user from token
        #     user = await get_current_user(request, db)
        #
        #     # Check if key already exists
        #     existing, is_duplicate = idempotency_service.check_or_create(
        #         db, user.id, scope, idempotency_key
        #     )
        #
        #     if is_duplicate and existing.result_ref_id:
        #         # Return cached result
        #         cached = idempotency_service.get_cached_result(db, existing)
        #         return JSONResponse(
        #             status_code=200,
        #             content=cached,
        #             headers={"X-Idempotency-Cached": "true"}
        #         )
        #
        #     # Store key in request state for use in handler
        #     request.state.idempotency_key = existing
        #     request.state.idempotency_scope = scope
        #
        # finally:
        #     db.close()

        # For Part I: Just proceed with request
        return await call_next(request)


# TODO (Part II): Add response interceptor to store results
# - After successful request, update idempotency key with result
# - Store result_ref_type and result_ref_id
# - Handle errors gracefully (don't cache failed requests)

# TODO (Part II): Add distributed locking
# - Prevent race conditions when same key arrives concurrently
# - Use PostgreSQL advisory locks or Redis locks

# TODO (Part II): Add metrics
# - Track idempotency hit rate
# - Monitor key usage patterns
# - Alert on unusual activity
