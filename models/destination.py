from sqlalchemy import VARCHAR, Enum

from models.base_model import BaseModel
from typing import List
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.iti_des import ItiDes

class Destination(BaseModel):
    __tablename__ = "destinations"

    name_destination: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)
    continent: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)
    type_destination: Mapped[str] = mapped_column(Enum("Divertente", "Romantica", name="tipoDest"), nullable=False)

    #relazione one-to-many con >1 places
    places: Mapped[List["Place"]] = relationship("Place", back_populates="destination",post_update=True, lazy="joined")


    #relazione one-to-many con >1 cruise, DepArr
    cruise_associations: Mapped[List["DepArr"]] = relationship("DepArr", back_populates="destination", post_update=True, lazy="joined")

    #cruises: Mapped[List["Cruise"]] = relationship(secondary="dep_arr", primaryjoin="Destination.id == foreign(DepArr.destination_id)",secondaryjoin="Cruise.id == foreign(DepArr.cruise_id)",viewonly=True,lazy="selectin")

    #many-to-many itineraries-destinations, iti_des
    itineraries_associations: Mapped[List["ItiDes"]] = relationship(ItiDes, back_populates="destination", post_update=True, lazy="joined")

    itineraries: Mapped[List["Itinerary"]] = relationship(secondary="iti_des", back_populates="destinations",post_update=True, lazy="joined")