from database.database_manager import Base
from sqlalchemy import UUID, VARCHAR, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Cabin(Base):
    __tablename__ = "cabins"

    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, nullable=False)
    type_cabin: Mapped[str] = mapped_column(Enum('singola','doppia','famigliare', name="tipoCab"), nullable=False)
    num_places: Mapped[int] = mapped_column(int, nullable=False)

    ship_id = mapped_column(VARCHAR, ForeignKey("ships.id"), nullable=False)
    ship = relationship("Ship", back_populates="cabins")
    cruises = relationship("Cruise", back_populates="ship") #reservations
    