"""
Order repository
"""
from sqlalchemy.orm import Session

from src.models.order import Order
from src.repositories.base import BaseRepository
from src.constants import OrderStatus, OrderSide


class OrderRepository(BaseRepository[Order]):
    """Repository for Order model"""

    def __init__(self):
        super().__init__(Order)

    def get_user_orders(
        self,
        db: Session,
        user_id: int,
        status: OrderStatus | None = None,
        side: OrderSide | None = None,
        limit: int = 100
    ) -> list[Order]:
        """Get orders for a user with filters"""
        query = db.query(Order).filter(Order.user_id == user_id)

        if status:
            query = query.filter(Order.status == status)

        if side:
            query = query.filter(Order.side == side)

        return query.order_by(Order.created_at.desc()).limit(limit).all()

    def get_pending_orders(self, db: Session, user_id: int) -> list[Order]:
        """Get all pending orders for a user"""
        return db.query(Order).filter(
            Order.user_id == user_id,
            Order.status == OrderStatus.PENDING
        ).all()


order_repository = OrderRepository()
