from database.database_manager import Base
from sqlalchemy import UUID, Enum, ForeignKey, VARCHAR, TIMESTAMP
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Cruise(Base):
    __tablename__ = "cruises"

    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, nullable=False)
    date_start: Mapped[TIMESTAMP]  = mapped_column(TIMESTAMP, nullable=False)
    date_end: Mapped[TIMESTAMP] = mapped_column(TIMESTAMP, nullable=False)
    type_cruise: Mapped[str] = mapped_column(Enum('Per famiglia e bambini' ,'Luna di miele tradizionale','Per famiglia','Luna di miele alternativa', name="tipocrociera"), nullable=False)

    ship_id = mapped_column(VARCHAR, ForeignKey("ships.id"), nullable=False)
    ship = relationship("Ship", back_populates="cruises")
    
