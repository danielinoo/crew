import datetime
from typing import List
from sqlalchemy import VARCHAR, DateTime, Enum, ForeignKey, Integer, event
from sqlalchemy.orm import Mapped, mapped_column, relationship, Session
from models.base_model import BaseModel

class Cruise(BaseModel):
    __tablename__ = "cruises"
    name_cruise : Mapped[str] = mapped_column(VARCHAR(100), nullable=False)
    date_start: Mapped[datetime.datetime]  = mapped_column(DateTime, nullable=False)
    date_end: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False)
    type_cruise: Mapped[str] = mapped_column(Enum('Per famiglia e bambini' ,'Luna di miele tradizionale','Per famiglia','Luna di miele alternativa', name="tipocrociera"), nullable=False)
    tot_cabins: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    #relazione many-to-one con 1 ship
    ship_id: Mapped[str] = mapped_column(ForeignKey("ships.id"), nullable=False)
    ship: Mapped["Ship"] = relationship("Ship",back_populates="cruises",post_update=True)
    
    #relazione many-to-one con 1 itinerary
    itinerary_id: Mapped[str] = mapped_column(ForeignKey("itineraries.id"), nullable=False)
    itinerary: Mapped["Itinerary"] = relationship(back_populates="cruises", post_update=True, lazy="selectin")
    
    #relazione one-to-many con >1 Reservation
    reservations: Mapped[List["Reservation"]] = relationship("Reservation", back_populates="cruise", post_update=True)

    #relazione one-to-many con >1 DepArr
    destination_associations: Mapped[List["DepArr"]] = relationship("DepArr", back_populates="cruise", passive_deletes=True, lazy="selectin")
 
    #destinations: Mapped[List["Destination"]] = relationship(secondary="dep_arr",primaryjoin="Cruise.id == foreign(DepArr.cruise_id)",secondaryjoin="Destination.id == foreign(DepArr.destination_id)",viewonly=True,lazy="selectin")

    img_url: Mapped[str] = mapped_column(VARCHAR, nullable=True)


# @event.listens_for(Cruise, "before_insert")
# def set_tot_cabins(mapper, connect, target):
#    if target.tot_cabins is None and target.ship is not None:
#         sess = object_session(target)
#         if sess:
#             sess.refresh(target.ship) 
#         target.tot_cabins = len(target.ship.cabins)

# @event.listens_for(Session, "before_flush")
# def set_cruise_tot_cabins(session, flush_context, instances):
#     for obj in session.new:
#         if isinstance(obj, Cruise) and obj.tot_cabins in (None, 0) and obj.ship is not None:
#             obj.tot_cabins = len(obj.ship.cabins)