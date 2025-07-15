from sqlalchemy import ForeignKey, Integer
from typing import List
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base_model import BaseModel
from models.cabins import Cabin
from models.cruise import Cruise
from models.customer import Customer

class Reservation(BaseModel):
    __tablename__ = "reservations"

    num_places: Mapped[int] = mapped_column(Integer, nullable=False)
    
    #relazione many-to-one con 1 customer
    customer_id: Mapped[str] = mapped_column(ForeignKey("customers.id"), nullable=False)
    customer: Mapped["Customer"] = relationship("Customer", back_populates="reservations")

    #relazione many-to-one con 1 cruise
    cruise_id: Mapped[str] = mapped_column(ForeignKey("cruises.id"), nullable=False)
    cruise: Mapped["Cruise"] = relationship("Cruise", back_populates="reservations")

    #relazione one-to-many con >1 cabins
    cabins: Mapped[List["Cabin"]] = relationship("Cabin", back_populates="reservations")
