"""
Authentication service
"""
from sqlalchemy.orm import Session

from src.core.security import verify_password, get_password_hash, create_access_token, create_refresh_token
from src.core.exceptions import AuthenticationError, DuplicateError
from src.repositories.user_repository import user_repository
from src.schemas.auth import UserRegister, UserLogin, Token
from src.models.user import User


class AuthService:
    """Service for user authentication and registration"""

    def register(self, db: Session, user_data: UserRegister) -> User:
        """
        Register a new user

        Args:
            db: Database session
            user_data: User registration data

        Returns:
            Created User

        Raises:
            DuplicateError: If email already exists
        """
        # Check if user already exists
        existing_user = user_repository.get_by_email(db, user_data.email)
        if existing_user:
            raise DuplicateError(f"User with email {user_data.email} already exists")

        # Hash password
        hashed_password = get_password_hash(user_data.password)

        # Create user
        user = user_repository.create(
            db,
            email=user_data.email,
            hashed_password=hashed_password,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            phone_number=user_data.phone_number,
        )

        return user

    def login(self, db: Session, credentials: UserLogin) -> Token:
        """
        Authenticate user and return tokens

        Args:
            db: Database session
            credentials: Login credentials

        Returns:
            JWT tokens

        Raises:
            AuthenticationError: If credentials are invalid
        """
        # Get user
        user = user_repository.get_active_by_email(db, credentials.email)
        if not user:
            raise AuthenticationError("Invalid email or password")

        # Verify password
        if not verify_password(credentials.password, user.hashed_password):
            raise AuthenticationError("Invalid email or password")

        # Create tokens
        access_token = create_access_token(data={"sub": str(user.id)})
        refresh_token = create_refresh_token(data={"sub": str(user.id)})

        return Token(
            access_token=access_token,
            refresh_token=refresh_token
        )

    def get_current_user(self, db: Session, user_id: int) -> User:
        """
        Get current authenticated user

        Args:
            db: Database session
            user_id: User ID from token

        Returns:
            User object

        Raises:
            AuthenticationError: If user not found or inactive
        """
        user = user_repository.get(db, user_id)
        if not user or not user.is_active:
            raise AuthenticationError("User not found or inactive")

        return user


auth_service = AuthService()
