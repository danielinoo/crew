from typing import List
from sqlalchemy import VARCHAR, Double, Enum, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base_model import BaseModel
# from models.ship import Ship

class Cabin(BaseModel):
    __tablename__ = "cabins"
    num: Mapped[str] = mapped_column(VARCHAR(5), nullable=False)
    type_cabin: Mapped[str] = mapped_column(Enum('singola','doppia','famigliare', name="tipoCab"), nullable=False)
    num_places: Mapped[int] = mapped_column(Integer, nullable=False)
    price: Mapped[float] = mapped_column(Double, nullable=False)

    #relazione many-to-one con 1 ship
    ship_id: Mapped[str] = mapped_column(ForeignKey("ships.id"), nullable=False)
    ship: Mapped["Ship"] = relationship("Ship", back_populates="cabins",post_update=True)

    #relazione many-to-one con 1 CabRes
    reservation_associations: Mapped[List["CabRes"]] = relationship("CabRes", back_populates="cabin", post_update=True)

    reservations: Mapped[List["Reservation"]] = relationship(secondary="cab_res", back_populates="cabins")

