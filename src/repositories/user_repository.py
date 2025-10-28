"""
User repository
"""
from sqlalchemy.orm import Session

from src.models.user import User
from src.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Repository for User model"""

    def __init__(self):
        super().__init__(User)

    def get_by_email(self, db: Session, email: str) -> User | None:
        """Get user by email"""
        return db.query(User).filter(User.email == email).first()

    def get_active_by_email(self, db: Session, email: str) -> User | None:
        """Get active user by email"""
        return db.query(User).filter(
            User.email == email,
            User.is_active == True
        ).first()


user_repository = UserRepository()
