
from typing import List, Optional, Type, TypeVar, Generic
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

T = TypeVar('T')
class BaseRepository(Generic[T]):
    def __init__(self, model: Type[T]):
        self.model = model

    def create(self, session: Session, **kwargs) -> T:
        """Create a new record"""
        try:
            db_obj = self.model(**kwargs)
            session.add(db_obj)
            session.flush()
            return db_obj
        except SQLAlchemyError as e:
            session.rollback()
            raise e    
    def get_by_id(self, session: Session, id: int) -> Optional[T]:
        """Get record by ID"""
        return session.query(self.model).filter(self.model.id == id).first() 
       
    def get_all(self, session: Session, skip: int = 0, limit: int = 100) -> List[T]:
        """Get all records with pagination"""
        return session.query(self.model).offset(skip).limit(limit).all()    
    
    def update(self, session: Session, id: int, **kwargs) -> Optional[T]:
        """Update a record"""
        try:
            db_obj = self.get_by_id(session, id)
            if db_obj:
                for key, value in kwargs.items():
                    setattr(db_obj, key, value)
                session.flush()
            return db_obj
        except SQLAlchemyError as e:
            session.rollback()
            raise e    
        
    def delete(self, session: Session, id: int) -> bool:
        """Delete a record"""
        try:
            db_obj = self.get_by_id(session, id)
            if db_obj:
                session.delete(db_obj)
                session.flush()
                return True
            return False
        except SQLAlchemyError as e:
            session.rollback()
            raise e# Specific repositories
