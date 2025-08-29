
from models.base_model import BaseModel
from typing import List
from sqlalchemy import VARCHAR 
from sqlalchemy.orm import Mapped, mapped_column, relationship


class Itinerary(BaseModel):
    __tablename__ = "itineraries"

    name_itinerary: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)

    #relazione one-to-many con >1 cruise
    cruises: Mapped[List["Cruise"]] = relationship("Cruise", back_populates="itinerary", post_update=True,lazy="selectin")

    # relazione one-to-many con >1 iti_des
    destination_associations: Mapped[List["ItiDes"]] = relationship("ItiDes", back_populates="itinerary", post_update=True,lazy="selectin")

    destinations: Mapped[List["Destination"]] = relationship(secondary="iti_des", back_populates="itineraries", post_update=True,lazy="selectin")