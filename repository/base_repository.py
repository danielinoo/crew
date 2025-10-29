from datetime import datetime
from sqlalchemy.inspection import inspect
from typing import List, Optional, Type, TypeVar, Generic
from sqlalchemy.orm import Session, load_only, raiseload
from sqlalchemy.exc import SQLAlchemyError
from uuid import UUID
from sqlalchemy import inspect, asc, desc

T = TypeVar('T')
class BaseRepository(Generic[T]):
    def __init__(self, model: Type[T]):
        self.model = model

    def create(self, session: Session, **kwargs) -> T:
        try:
            db_obj = self.model(**kwargs)
            session.add(db_obj)
            session.commit()
            session.refresh(db_obj)
            return db_obj
        except SQLAlchemyError as e:
            session.rollback()
            raise e    
        
    def get_by_id(self, session: Session, id: UUID) -> Optional[T]:
        """Get record by ID"""
        return session.query(self.model).filter(self.model.id == id).first() 
       
    def get_all(self, session: Session, skip: int = 0, limit: int = 100) -> List[T]:
        #Get all records with pagination
        #return session.query(self.model).offset(skip).limit(limit).all()    
       
        # Prendo solo le colonne del modello principale (esclude relazioni)
        columns = [getattr(self.model, c.key) for c in inspect(self.model).mapper.column_attrs]

          # raiseload('*') vieta caricamento di qualsiasi relazione  load_only(*columns)-> carica solo le colonne specifiche
        return session.query(self.model).options(load_only(*columns),raiseload('*')).offset(skip).limit(limit).all()

    def add_img(self, session: Session, id: UUID, img_url: str) -> Optional[T]:
        """Aggiorna solo l'img_url di un record usando update()"""
        if not isinstance(img_url, str):
            raise TypeError("img_url deve essere una stringa")
        try:
            updated_rows = (
                session.query(self.model)
                .filter(self.model.id == id)
                .update(
                    {"img_url": img_url, "updated_at": datetime.now()},
                    synchronize_session="fetch"
                )
            )
            if updated_rows == 0:
                return None  # Nessun record trovato  
            session.commit()
            return session.query(self.model).filter(self.model.id == id).first()
        except SQLAlchemyError as e:
            session.rollback()
            raise e
        
    def update(self, session: Session, id: UUID, **kwargs) -> Optional[T]:
        """Update a record"""
        try:
            db_obj = self.get_by_id(session, id)
            if db_obj:
                for key, value in kwargs.items():
                    setattr(db_obj, key, value)
                setattr(db_obj, "updated_at", datetime.now())
                session.commit()
                session.refresh(db_obj)
            return db_obj
        except SQLAlchemyError as e:
            session.rollback()
            raise e    
        
    def whole_update(self, session: Session, id: int, schema: T):
        session.query(self.model).filter(self.model.id == id).update(schema.dict())
        session.commit()
        return schema
        
    def delete_by_id(self, session: Session, id: UUID) -> bool:
        """Delete a record"""
        try:
            db_obj = self.get_by_id(session, id)
            if db_obj:
                session.delete(db_obj)
                session.commit()
                return True
            return False
        except SQLAlchemyError as e:
            session.rollback()
            raise e

    def deactivate(self, session: Session, id: UUID):
        try:
            db_obj = self.get_by_id(session, id)
            if db_obj:
                setattr(db_obj, "is_enabled", False)
                session.commit()
                session.refresh(db_obj)
            return db_obj
        except SQLAlchemyError as e:
            session.rollback()
            raise e

    def filter_all(
        self,
        session: Session,
        column_sort: Optional[str] = None,
        order: Optional[str] = "asc",  # solo order
        columns_search: Optional[str] = None,
        text: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ):
        # Normalizza order
        if order is None:
            order = "asc"
        order = order.lower()
        if order not in ("asc", "desc"):
            raise ValueError("order must be 'asc' or 'desc'")
        is_ascending = order == "asc"

        # Carica tutte le colonne
        columns = [getattr(self.model, c.key) for c in inspect(self.model).mapper.column_attrs]
        query = session.query(self.model).options(load_only(*columns))

        # Filtro testo
        if columns_search and text is not None:
            if not hasattr(self.model, columns_search):
                raise ValueError(f"Model {self.model.__name__} has no column '{columns_search}'")
            column_attr = getattr(self.model, columns_search)
            query = query.filter(column_attr.ilike(f"%{text}%"))

        # Ordinamento
        if column_sort:
            if not hasattr(self.model, column_sort):
                raise ValueError(f"Model {self.model.__name__} has no column '{column_sort}'")
            sort_attr = getattr(self.model, column_sort)
            query = query.order_by(asc(sort_attr) if is_ascending else desc(sort_attr))

        query = query.offset(skip).limit(limit)
        return query.all()
