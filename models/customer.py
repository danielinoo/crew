from typing import List
from sqlalchemy import VARCHAR 
from sqlalchemy.orm import Mapped, mapped_column, relationship
import datetime
from models.reservation import Reservation
from models.user import User
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Customer(User):
    __tablename__ = "customers"

    name_costumer: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)
    surname: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)
    date_birth: Mapped[datetime.datetime] = mapped_column(datetime.datetime, nullable=False)
    address_costumer: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)

    __mapper_args__ = {
        "polymorphic_identity": "Cliente",
    }

    #relazione one-to-many con >1 reservations
    reservations: Mapped[List["Reservation"]] = relationship("Reservation", back_populates="costumer")
