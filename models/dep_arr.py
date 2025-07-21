import datetime
from sqlalchemy import DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base_model import BaseModel
#from models.cruise import Cruise
#from models.destination import Destination

class DepArr(BaseModel):
    __tablename__ = "dep_arr"

    arrive: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False)
    departure: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False)

    #relazione many-to-one con 1 cruise e 1 destination
    cruise_id: Mapped[str] = mapped_column(ForeignKey("cruises.id"), nullable=False) 
    cruise: Mapped["Cruise"] = relationship("Cruise", back_populates="destination_associations",post_update=True, lazy="joined")

    destination_id: Mapped[str] = mapped_column(ForeignKey("destinations.id"), nullable=False)
    destination: Mapped["Destination"] = relationship("Destination", back_populates="cruise_associations",post_update=True, lazy="joined")

    """
    trigger: 
    dep_arr.cruise_id deve essere contenuto in itineraries.cruises

    """