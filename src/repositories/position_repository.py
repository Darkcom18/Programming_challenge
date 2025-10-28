"""
Position repository
"""
from sqlalchemy.orm import Session, joinedload

from src.models.position import Position
from src.repositories.base import BaseRepository


class PositionRepository(BaseRepository[Position]):
    """Repository for Position model"""

    def __init__(self):
        super().__init__(Position)

    def get_user_positions(self, db: Session, user_id: int) -> list[Position]:
        """Get all positions for a user with instrument data"""
        return db.query(Position).options(
            joinedload(Position.instrument)
        ).filter(
            Position.user_id == user_id,
            Position.quantity > 0
        ).all()

    def get_user_position(
        self,
        db: Session,
        user_id: int,
        instrument_id: int
    ) -> Position | None:
        """Get a specific position for a user"""
        return db.query(Position).filter(
            Position.user_id == user_id,
            Position.instrument_id == instrument_id
        ).first()

    def update_position(
        self,
        db: Session,
        user_id: int,
        instrument_id: int,
        quantity_change: float,
        cost_change: float
    ) -> Position:
        """
        Update or create a position

        Args:
            user_id: User ID
            instrument_id: Instrument ID
            quantity_change: Change in quantity (positive for buy, negative for sell)
            cost_change: Change in total cost (positive for buy, negative for sell)

        Returns:
            Updated or created Position
        """
        position = self.get_user_position(db, user_id, instrument_id)

        if position:
            # Update existing position
            new_quantity = float(position.quantity) + quantity_change
            new_total_cost = float(position.total_cost) + cost_change

            if new_quantity > 0:
                position.quantity = new_quantity
                position.total_cost = new_total_cost
                position.average_cost = new_total_cost / new_quantity
            else:
                # Position closed, set to zero
                position.quantity = 0
                position.total_cost = 0
                position.average_cost = 0

            db.commit()
            db.refresh(position)
        else:
            # Create new position
            position = self.create(
                db,
                user_id=user_id,
                instrument_id=instrument_id,
                quantity=quantity_change,
                total_cost=cost_change,
                average_cost=cost_change / quantity_change if quantity_change > 0 else 0
            )

        return position


position_repository = PositionRepository()
