"""
Portfolio service for portfolio management and performance tracking
"""
from decimal import Decimal
from sqlalchemy.orm import Session

from src.repositories.position_repository import position_repository
from src.repositories.transaction_repository import transaction_repository
from src.schemas.portfolio import PortfolioSummary, PositionWithInstrument
from src.models.position import Position


class PortfolioService:
    """Service for portfolio operations"""

    def get_portfolio_summary(self, db: Session, user_id: int) -> PortfolioSummary:
        """
        Get complete portfolio summary

        Args:
            db: Database session
            user_id: User ID

        Returns:
            Portfolio summary with positions and performance
        """
        # Get all positions
        positions = position_repository.get_user_positions(db, user_id)

        # Calculate totals
        total_value = Decimal(0)
        total_cost = Decimal(0)

        position_responses = []
        for position in positions:
            total_value += Decimal(str(position.current_value))
            total_cost += position.total_cost

            # Convert to response schema
            position_responses.append(PositionWithInstrument(
                id=position.id,
                user_id=position.user_id,
                instrument_id=position.instrument_id,
                quantity=position.quantity,
                average_cost=position.average_cost,
                total_cost=position.total_cost,
                current_value=position.current_value,
                profit_loss=position.profit_loss,
                profit_loss_percentage=position.profit_loss_percentage,
                created_at=position.created_at,
                updated_at=position.updated_at,
                instrument=position.instrument,
            ))

        # Get cash balance
        cash_balance = Decimal(str(transaction_repository.get_user_balance(db, user_id)))

        # Calculate overall performance
        total_profit_loss = total_value - total_cost
        total_profit_loss_percentage = (
            float(total_profit_loss / total_cost * 100) if total_cost > 0 else 0.0
        )

        return PortfolioSummary(
            total_value=total_value,
            total_cost=total_cost,
            total_profit_loss=total_profit_loss,
            total_profit_loss_percentage=total_profit_loss_percentage,
            cash_balance=cash_balance,
            positions=position_responses,
        )

    def get_positions(self, db: Session, user_id: int) -> list[Position]:
        """Get all positions for a user"""
        return position_repository.get_user_positions(db, user_id)

    def get_position(
        self,
        db: Session,
        user_id: int,
        instrument_id: int
    ) -> Position | None:
        """Get a specific position"""
        return position_repository.get_user_position(db, user_id, instrument_id)


portfolio_service = PortfolioService()
