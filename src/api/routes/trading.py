"""
Trading routes
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.core.exceptions import (
    NotFoundError,
    ValidationError,
    InsufficientFundsError,
    InsufficientPositionError,
    OrderExecutionError
)
from src.schemas.order import OrderCreate, OrderResponse, OrderWithInstrument, OrderListParams
from src.services.trading_service import trading_service
from src.api.dependencies import get_current_user
from src.models.user import User
from src.constants import OrderStatus, OrderSide


router = APIRouter(prefix="/orders", tags=["Trading"])


@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def place_order(
    order_data: OrderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Place a buy or sell order

    - **instrument_id**: ID of the instrument to trade
    - **side**: "buy" or "sell"
    - **type**: "market" or "limit"
    - **quantity**: Number of shares/units to trade
    - **limit_price**: Price limit for limit orders (optional for market orders)
    """
    try:
        order = trading_service.place_order(db, current_user.id, order_data)
        return order
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except InsufficientFundsError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except InsufficientPositionError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except OrderExecutionError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("", response_model=list[OrderResponse])
def list_orders(
    status: OrderStatus | None = Query(None, description="Filter by order status"),
    side: OrderSide | None = Query(None, description="Filter by buy/sell"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's order history

    - **status**: Optional filter by order status
    - **side**: Optional filter by buy/sell
    """
    orders = trading_service.get_user_orders(
        db,
        current_user.id,
        status=status,
        side=side
    )
    return orders


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get details of a specific order
    """
    from src.repositories.order_repository import order_repository

    order = order_repository.get(db, order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    if order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this order"
        )

    return order


@router.post("/{order_id}/cancel", response_model=OrderResponse)
def cancel_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cancel a pending order

    Only pending orders can be cancelled
    """
    try:
        order = trading_service.cancel_order(db, current_user.id, order_id)
        return order
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
