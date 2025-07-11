from database.database_manager import Base
from sqlalchemy import Enum, ForeignKey, TIMESTAMP
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base_model import BaseModel
from models.itinerary import Itinerary
from models.ship import Ship

class Cruise(BaseModel):
    __tablename__ = "cruises"

    date_start: Mapped[TIMESTAMP]  = mapped_column(TIMESTAMP, nullable=False)
    date_end: Mapped[TIMESTAMP] = mapped_column(TIMESTAMP, nullable=False)
    type_cruise: Mapped[str] = mapped_column(Enum('Per famiglia e bambini' ,'Luna di miele tradizionale','Per famiglia','Luna di miele alternativa', name="tipocrociera"), nullable=False)

    #relazione many-to-one con 1 ship
    ship_id: Mapped[str] = mapped_column(ForeignKey("ships.id"), nullable=False)
    ship: Mapped["Ship"] = relationship("Ship", back_populates="cruises")
    
    #relazione many-to-one con 1 itinerary
    itinerary_id: Mapped[str] = mapped_column(ForeignKey("itineraries.id"), nullable=False)
    itinerary: Mapped["Itinerary"] = relationship("Itinerary", back_populates="cruises")