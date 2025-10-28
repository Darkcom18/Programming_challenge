"""
Base repository with generic CRUD operations
"""
from typing import TypeVar, Generic, Type, List
from sqlalchemy.orm import Session
from sqlalchemy import select

from src.core.database import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """
    Generic repository for CRUD operations

    Usage:
        user_repo = BaseRepository(User)
        user = user_repo.get(db, id=1)
    """

    def __init__(self, model: Type[ModelType]):
        self.model = model

    def get(self, db: Session, id: int) -> ModelType | None:
        """Get a single record by ID"""
        return db.query(self.model).filter(self.model.id == id).first()

    def get_multi(
        self,
        db: Session,
        *,
        skip: int = 0,
        limit: int = 100,
        **filters
    ) -> List[ModelType]:
        """Get multiple records with pagination and filters"""
        query = db.query(self.model)

        # Apply filters
        for key, value in filters.items():
            if value is not None and hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)

        return query.offset(skip).limit(limit).all()

    def create(self, db: Session, **obj_data) -> ModelType:
        """Create a new record"""
        db_obj = self.model(**obj_data)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(self, db: Session, *, db_obj: ModelType, **update_data) -> ModelType:
        """Update an existing record"""
        for field, value in update_data.items():
            if value is not None and hasattr(db_obj, field):
                setattr(db_obj, field, value)

        db.commit()
        db.refresh(db_obj)
        return db_obj

    def delete(self, db: Session, *, id: int) -> ModelType | None:
        """Delete a record by ID"""
        obj = self.get(db, id=id)
        if obj:
            db.delete(obj)
            db.commit()
        return obj

    def count(self, db: Session, **filters) -> int:
        """Count records with filters"""
        query = db.query(self.model)

        for key, value in filters.items():
            if value is not None and hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)

        return query.count()
