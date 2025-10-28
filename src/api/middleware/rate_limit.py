"""
Rate Limiting Middleware

Prevents abuse by limiting request rates per user/IP.
"""
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Middleware for rate limiting API requests.

    Limits requests per:
    - IP address (unauthenticated)
    - User ID (authenticated)

    Rate limits:
    - 100 requests per minute per IP (unauthenticated)
    - 1000 requests per minute per user (authenticated)
    - Special limits for sensitive endpoints (login, MFA)

    TODO (Part II):
        - Implement using Redis for distributed rate limiting
        - Use sliding window or token bucket algorithm
        - Different limits for different endpoint groups
        - Whitelist trusted IPs
    """

    # Rate limit configurations
    LIMITS = {
        "default": {"requests": 100, "window": 60},  # 100 req/min
        "authenticated": {"requests": 1000, "window": 60},  # 1000 req/min
        "auth": {"requests": 10, "window": 60},  # 10 login attempts/min
        "trading": {"requests": 50, "window": 60},  # 50 orders/min
    }

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Check rate limit before processing request.

        Args:
            request: Incoming request
            call_next: Next middleware/handler

        Returns:
            Response or 429 Too Many Requests

        Example response when rate limited:
        {
            "detail": "Rate limit exceeded. Try again in 45 seconds.",
            "retry_after": 45
        }
        """
        # TODO (Part II): Implement rate limiting logic
        # from src.core.cache import redis_client
        #
        # # Determine rate limit key
        # user_id = getattr(request.state, "user_id", None)
        # ip_address = request.client.host if request.client else "unknown"
        #
        # if user_id:
        #     rate_key = f"rate_limit:user:{user_id}"
        #     limit_config = self.LIMITS["authenticated"]
        # else:
        #     rate_key = f"rate_limit:ip:{ip_address}"
        #     limit_config = self.LIMITS["default"]
        #
        # # Apply stricter limits for auth endpoints
        # if request.url.path.startswith("/auth"):
        #     limit_config = self.LIMITS["auth"]
        # elif request.url.path.startswith("/orders"):
        #     limit_config = self.LIMITS["trading"]
        #
        # # Check rate limit using Redis
        # current = redis_client.incr(rate_key)
        # if current == 1:
        #     # First request in window, set expiration
        #     redis_client.expire(rate_key, limit_config["window"])
        #
        # if current > limit_config["requests"]:
        #     # Rate limit exceeded
        #     ttl = redis_client.ttl(rate_key)
        #     return JSONResponse(
        #         status_code=429,
        #         content={
        #             "detail": f"Rate limit exceeded. Try again in {ttl} seconds.",
        #             "retry_after": ttl
        #         },
        #         headers={"Retry-After": str(ttl)}
        #     )

        # For Part I: No rate limiting implemented
        response = await call_next(request)

        # TODO (Part II): Add rate limit headers to response
        # response.headers["X-RateLimit-Limit"] = str(limit_config["requests"])
        # response.headers["X-RateLimit-Remaining"] = str(limit_config["requests"] - current)
        # response.headers["X-RateLimit-Reset"] = str(int(time.time()) + ttl)

        return response


# TODO (Part II): Implement Redis integration
# import redis
# redis_client = redis.Redis(
#     host=settings.REDIS_HOST,
#     port=settings.REDIS_PORT,
#     password=settings.REDIS_PASSWORD,
#     decode_responses=True
# )

# TODO (Part II): Implement sliding window algorithm
# - More accurate than fixed window
# - Prevents burst at window boundaries
# - Use sorted sets in Redis

# TODO (Part II): Add bypass mechanisms
# - Whitelist for admin IPs
# - Higher limits for premium users
# - Bypass for internal services

# TODO (Part II): Add monitoring
# - Track rate limit violations
# - Alert on high violation rates (possible attack)
# - Dashboard for rate limit metrics

# TODO (Part II): Implement distributed rate limiting
# - Use Redis for multi-instance deployments
# - Handle Redis failures gracefully
# - Fall back to in-memory limits if Redis unavailable

# Example sliding window implementation:
# def check_rate_limit_sliding_window(key: str, limit: int, window: int) -> bool:
#     """
#     Check rate limit using sliding window.
#
#     Args:
#         key: Rate limit key
#         limit: Maximum requests allowed
#         window: Time window in seconds
#
#     Returns:
#         True if within limit, False if exceeded
#     """
#     now = time.time()
#     window_start = now - window
#
#     # Remove old entries
#     redis_client.zremrangebyscore(key, 0, window_start)
#
#     # Count requests in current window
#     current = redis_client.zcard(key)
#
#     if current >= limit:
#         return False
#
#     # Add current request
#     redis_client.zadd(key, {str(now): now})
#     redis_client.expire(key, window)
#
#     return True
