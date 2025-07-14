from sqlalchemy import VARCHAR, Enum
from models.base_model import BaseModel
from typing import List
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.itinerary import Itinerary
from models.place import Place


class Destination(BaseModel):
    __tablename__ = "destinations"

    name_destination: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)
    continent: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)
    type_destination: Mapped[str] = mapped_column(Enum("Divertente", "Romantica", name="tipoDest"), nullable=False)

    #relazione many-to-many con >1 itineraries
    itineraries: Mapped[List["Itinerary"]] = relationship("Itinerary", back_populates="destination")

    #relazione one-to-many con >1 places
    places: Mapped[List["Place"]] = relationship("Place", back_populates="destination")