from datetime import datetime
from sqlalchemy import UUID, Boolean, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.ext.declarative import declarative_base
import uuid 

#funzione che crea una classe di base da cui tutti i modelli ereditano
Base = declarative_base()

class BaseModel(Base):
    __abstract__ = True
    
    id: Mapped[UUID] = mapped_column(UUID, primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), onupdate=func.now())
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=True)