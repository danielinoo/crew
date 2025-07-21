from typing import List
from sqlalchemy import Enum, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base_model import BaseModel

class Cabin(BaseModel):
    __tablename__ = "cabins"

    type_cabin: Mapped[str] = mapped_column(Enum('singola','doppia','famigliare', name="tipoCab"), nullable=False)
    num_places: Mapped[int] = mapped_column(Integer, nullable=False)

    # #relazione many-to-many con >1 reservation
    # reservations: Mapped[List["Reservation"]] = relationship("Reservation", back_populates="cabins",post_update=True, lazy="joined")

    #relazione many-to-one con 1 ship
    #ship_id: Mapped[str] = mapped_column(ForeignKey("ships.id"), nullable=False)
    #ship: Mapped["Ship"] = relationship("Ship", back_populates="cabins",post_update=True, lazy="joined")

    #relazione many-to-one con 1 CabRes
    #cab_res: Mapped[List["CabRes"]] = relationship("CabRes", back_populates="cabin", post_update=True, lazy="joined")


    