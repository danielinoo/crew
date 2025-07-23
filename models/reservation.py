from sqlalchemy import ForeignKey, Integer
from typing import List
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base_model import BaseModel
# from models.cruise import Cruise
# from models.customer import Customer

class Reservation(BaseModel):
    __tablename__ = "reservations"

    num_places: Mapped[int] = mapped_column(Integer, nullable=False)
    
    #relazione many-to-one con 1 customer
    customer_id: Mapped[str] = mapped_column(ForeignKey("customers.id"), nullable=False)
    customer: Mapped["Customer"] = relationship("Customer", back_populates="reservations",post_update=True, lazy="joined")

    #relazione many-to-one con 1 cruise
    cruise_id: Mapped[str] = mapped_column(ForeignKey("cruises.id"), nullable=False)
    cruise: Mapped["Cruise"] = relationship("Cruise", back_populates="reservations",post_update=True ,lazy="joined")

    #relazione one-to-many con >1 CabRes
    cabin_associations: Mapped[List["CabRes"]] = relationship("CabRes", back_populates="reservation", post_update=True,lazy="joined")

    cabins: Mapped[List["Cabin"]] = relationship(secondary="cab_res", back_populates="reservations")