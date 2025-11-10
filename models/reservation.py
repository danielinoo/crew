from datetime import datetime
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer
from typing import List
from sqlalchemy.orm import Mapped, mapped_column, relationship
from models.base_model import BaseModel

class Reservation(BaseModel):
    __tablename__ = "reservations"

    num_places: Mapped[int] = mapped_column(Integer, nullable=False)
    cancelled: Mapped[bool] = mapped_column(Boolean, nullable=True)
    cancelled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=None)
    
    #relazione many-to-one con 1 customer
    customer_id: Mapped[str] = mapped_column(ForeignKey("customers.id"), nullable=False)
    customer: Mapped["Customer"] = relationship("Customer", back_populates="reservations",post_update=True)

    #relazione many-to-one con 1 cruise
    cruise_id: Mapped[str] = mapped_column(ForeignKey("cruises.id"), nullable=False)
    cruise: Mapped["Cruise"] = relationship("Cruise", back_populates="reservations",post_update=True ,lazy="joined")

    #relazione one-to-many con >1 CabRes
    cabin_associations: Mapped[List["CabRes"]] = relationship("CabRes", back_populates="reservation", post_update=True,lazy="joined")

    cabins: Mapped[List["Cabin"]] = relationship(secondary="cab_res", back_populates="reservations", post_update=True,  lazy="selectin")