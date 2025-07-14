from models.base_model import BaseModel
from typing import List
from sqlalchemy import VARCHAR 
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.cruise import Cruise
from models.destination import Destination

class Itinerary(BaseModel):
    __tablename__ = "itineraries"

    name_itinerary: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)

    #relazione one-to-many con >1 cruise
    cruises: Mapped[List["Cruise"]] = relationship("Cruise", back_populates="itinerary")

    #relazione many-to-many con >1 destinations
    destinations: Mapped[List["Destination"]] = relationship("Destination", back_populates="itinerary")
