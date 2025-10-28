"""
Custom exception classes
"""


class BrokerageException(Exception):
    """Base exception for all brokerage errors"""
    def __init__(self, message: str, code: str = "INTERNAL_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)


class AuthenticationError(BrokerageException):
    """Authentication failed"""
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, code="AUTH_ERROR")


class AuthorizationError(BrokerageException):
    """User not authorized to perform action"""
    def __init__(self, message: str = "Not authorized"):
        super().__init__(message, code="AUTHORIZATION_ERROR")


class NotFoundError(BrokerageException):
    """Resource not found"""
    def __init__(self, message: str = "Resource not found"):
        super().__init__(message, code="NOT_FOUND")


class ValidationError(BrokerageException):
    """Validation error"""
    def __init__(self, message: str):
        super().__init__(message, code="VALIDATION_ERROR")


class InsufficientFundsError(BrokerageException):
    """Insufficient funds for transaction"""
    def __init__(self, message: str = "Insufficient funds"):
        super().__init__(message, code="INSUFFICIENT_FUNDS")


class InsufficientPositionError(BrokerageException):
    """Insufficient position to sell"""
    def __init__(self, message: str = "Insufficient position"):
        super().__init__(message, code="INSUFFICIENT_POSITION")


class OrderExecutionError(BrokerageException):
    """Order execution failed"""
    def __init__(self, message: str = "Order execution failed"):
        super().__init__(message, code="ORDER_EXECUTION_ERROR")


class ExchangeError(BrokerageException):
    """Exchange API error"""
    def __init__(self, message: str = "Exchange error"):
        super().__init__(message, code="EXCHANGE_ERROR")


class DuplicateError(BrokerageException):
    """Duplicate resource"""
    def __init__(self, message: str = "Resource already exists"):
        super().__init__(message, code="DUPLICATE_ERROR")


class ConflictError(BrokerageException):
    """Request conflicts with existing resource (e.g., idempotency key conflict)"""
    def __init__(self, message: str = "Request conflicts with existing resource"):
        super().__init__(message, code="CONFLICT_ERROR")
