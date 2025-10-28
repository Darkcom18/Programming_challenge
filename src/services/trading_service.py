"""
Trading service for order execution
"""
from decimal import Decimal
from sqlalchemy.orm import Session

from src.core.exceptions import (
    NotFoundError,
    ValidationError,
    InsufficientFundsError,
    InsufficientPositionError,
    OrderExecutionError
)
from src.repositories.order_repository import order_repository
from src.repositories.instrument_repository import instrument_repository
from src.repositories.transaction_repository import transaction_repository
from src.repositories.position_repository import position_repository
from src.schemas.order import OrderCreate
from src.models.order import Order
from src.constants import OrderSide, OrderStatus, TransactionType, TransactionStatus


class TradingService:
    """Service for trading operations"""

    def place_order(
        self,
        db: Session,
        user_id: int,
        order_data: OrderCreate
    ) -> Order:
        """
        Place a buy or sell order

        Args:
            db: Database session
            user_id: User ID
            order_data: Order details

        Returns:
            Created Order

        Raises:
            NotFoundError: If instrument not found
            ValidationError: If order data is invalid
            InsufficientFundsError: If not enough cash for buy order
            InsufficientPositionError: If not enough position for sell order
        """
        # Get instrument
        instrument = instrument_repository.get(db, order_data.instrument_id)
        if not instrument:
            raise NotFoundError("Instrument not found")

        if not instrument.is_tradable:
            raise ValidationError("Instrument is not tradable")

        if not instrument.current_price:
            raise ValidationError("Instrument price not available")

        # Calculate order details
        execution_price = instrument.current_price
        total_amount = execution_price * order_data.quantity

        # Validate order based on side
        if order_data.side == OrderSide.BUY:
            self._validate_buy_order(db, user_id, total_amount)
        else:  # SELL
            self._validate_sell_order(db, user_id, order_data.instrument_id, order_data.quantity)

        # Create order
        order = order_repository.create(
            db,
            user_id=user_id,
            instrument_id=order_data.instrument_id,
            side=order_data.side,
            type=order_data.type,
            status=OrderStatus.PENDING,
            quantity=order_data.quantity,
            limit_price=order_data.limit_price,
        )

        # Execute order immediately (mock execution)
        try:
            self._execute_order(db, order, execution_price)
        except Exception as e:
            order.status = OrderStatus.FAILED
            db.commit()
            raise OrderExecutionError(f"Order execution failed: {str(e)}")

        return order

    def _validate_buy_order(self, db: Session, user_id: int, total_amount: Decimal) -> None:
        """Validate user has sufficient funds for buy order"""
        cash_balance = transaction_repository.get_user_balance(db, user_id)
        if cash_balance < float(total_amount):
            raise InsufficientFundsError(
                f"Insufficient funds. Required: ${total_amount:.2f}, Available: ${cash_balance:.2f}"
            )

    def _validate_sell_order(
        self,
        db: Session,
        user_id: int,
        instrument_id: int,
        quantity: Decimal
    ) -> None:
        """Validate user has sufficient position for sell order"""
        position = position_repository.get_user_position(db, user_id, instrument_id)
        if not position or position.quantity < quantity:
            current_quantity = position.quantity if position else 0
            raise InsufficientPositionError(
                f"Insufficient position. Required: {quantity}, Available: {current_quantity}"
            )

    def _execute_order(self, db: Session, order: Order, execution_price: Decimal) -> None:
        """
        Execute an order

        Updates order status, creates transaction, and updates position
        """
        order.executed_price = execution_price
        order.filled_quantity = order.quantity
        order.total_amount = execution_price * order.quantity
        order.status = OrderStatus.EXECUTED

        # Create transaction
        transaction_type = TransactionType.BUY if order.side == OrderSide.BUY else TransactionType.SELL
        transaction = transaction_repository.create(
            db,
            user_id=order.user_id,
            order_id=order.id,
            type=transaction_type,
            status=TransactionStatus.COMPLETED,
            amount=order.total_amount,
            description=f"{order.side.value.upper()} {order.quantity} {order.instrument.symbol}",
        )

        # Update position
        if order.side == OrderSide.BUY:
            position_repository.update_position(
                db,
                user_id=order.user_id,
                instrument_id=order.instrument_id,
                quantity_change=float(order.quantity),
                cost_change=float(order.total_amount),
            )
        else:  # SELL
            position_repository.update_position(
                db,
                user_id=order.user_id,
                instrument_id=order.instrument_id,
                quantity_change=-float(order.quantity),
                cost_change=-float(order.total_amount),
            )

        db.commit()

    def get_user_orders(
        self,
        db: Session,
        user_id: int,
        status: OrderStatus | None = None,
        side: OrderSide | None = None
    ) -> list[Order]:
        """Get user's orders with filters"""
        return order_repository.get_user_orders(db, user_id, status=status, side=side)

    def cancel_order(self, db: Session, user_id: int, order_id: int) -> Order:
        """
        Cancel a pending order

        Args:
            db: Database session
            user_id: User ID
            order_id: Order ID

        Returns:
            Cancelled Order

        Raises:
            NotFoundError: If order not found
            ValidationError: If order cannot be cancelled
        """
        order = order_repository.get(db, order_id)
        if not order:
            raise NotFoundError("Order not found")

        if order.user_id != user_id:
            raise ValidationError("Order does not belong to user")

        if order.status != OrderStatus.PENDING:
            raise ValidationError(f"Cannot cancel order with status: {order.status}")

        order.status = OrderStatus.CANCELLED
        db.commit()
        db.refresh(order)

        return order


trading_service = TradingService()
