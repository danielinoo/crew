from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base_model import BaseModel
#from models.destination import Destination
#from models.itinerary import Itinerary

class ItiDes(BaseModel):
    __tablename__ = "iti_des"

    #relazione many-to-one con 1 cruise e 1 destination
    itinerary_id: Mapped[str] = mapped_column(ForeignKey("itineraries.id"), nullable=False) 
    itinerary: Mapped["Itinerary"] = relationship("Itinerary", back_populates="destination_associations",post_update=True, lazy="joined")

    destination_id: Mapped[str] = mapped_column(ForeignKey("destinations.id"), nullable=False)
    destination: Mapped["Destination"] = relationship("Destination", back_populates="itineraries_associations",post_update=True, lazy="joined")

