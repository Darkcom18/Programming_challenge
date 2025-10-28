"""
Global error handling middleware
"""
import logging
from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from src.core.exceptions import BrokerageException

logger = logging.getLogger(__name__)


class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    """
    Middleware to handle exceptions globally

    Catches all BrokerageException instances and converts them to
    appropriate HTTP responses
    """

    async def dispatch(self, request: Request, call_next):
        try:
            response = await call_next(request)
            return response
        except BrokerageException as e:
            # Handle custom brokerage exceptions
            logger.error(f"Brokerage error: {e.code} - {e.message}")

            # Map exception types to HTTP status codes
            status_code_map = {
                "AUTH_ERROR": status.HTTP_401_UNAUTHORIZED,
                "AUTHORIZATION_ERROR": status.HTTP_403_FORBIDDEN,
                "NOT_FOUND": status.HTTP_404_NOT_FOUND,
                "VALIDATION_ERROR": status.HTTP_400_BAD_REQUEST,
                "INSUFFICIENT_FUNDS": status.HTTP_400_BAD_REQUEST,
                "INSUFFICIENT_POSITION": status.HTTP_400_BAD_REQUEST,
                "ORDER_EXECUTION_ERROR": status.HTTP_500_INTERNAL_SERVER_ERROR,
                "EXCHANGE_ERROR": status.HTTP_502_BAD_GATEWAY,
                "DUPLICATE_ERROR": status.HTTP_409_CONFLICT,
            }

            status_code = status_code_map.get(e.code, status.HTTP_500_INTERNAL_SERVER_ERROR)

            return JSONResponse(
                status_code=status_code,
                content={
                    "error": e.code,
                    "message": e.message,
                }
            )
        except Exception as e:
            # Handle unexpected exceptions
            logger.exception(f"Unexpected error: {str(e)}")

            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "error": "INTERNAL_ERROR",
                    "message": "An unexpected error occurred",
                }
            )
