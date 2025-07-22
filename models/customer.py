from typing import List
import uuid
from sqlalchemy import VARCHAR, DateTime, ForeignKey 
from sqlalchemy.orm import Mapped, mapped_column, relationship
import datetime
from models.base_model import BaseModel

class Customer(BaseModel):
    __tablename__ = "customers"

    id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)

    name_customer: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)
    surname: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)
    date_birth: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False)
    address_customer: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)

        #relazione one-to-many con >1 reservations
    #reservations: Mapped[List["Reservation"]] = relationship("Reservation", back_populates="customer",post_update=True)
    #relazione one-to-many con >1 reservations
    reservations: Mapped[List["Reservation"]] = relationship("Reservation", back_populates="customer",post_update=True, lazy="joined")
