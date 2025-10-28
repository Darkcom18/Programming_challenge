"""
Common schemas used across the application
"""
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class TimestampSchema(BaseModel):
    """Base schema with timestamp fields"""
    model_config = ConfigDict(from_attributes=True)

    created_at: datetime
    updated_at: datetime


class PaginationParams(BaseModel):
    """Pagination parameters"""
    page: int = 1
    page_size: int = 20


class PaginatedResponse(BaseModel):
    """Generic paginated response"""
    total: int
    page: int
    page_size: int
    total_pages: int
    items: list
