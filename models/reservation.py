from database.database_manager import Base
from sqlalchemy import TIMESTAMP, UUID, VARCHAR, Enum, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Reservation(Base):
    __tablename__ = "reservations"

    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, nullable=False)
    istante: Mapped[TIMESTAMP] = mapped_column(TIMESTAMP)
    num_places: Mapped[int] = mapped_column(int, nullable=False)

    customer_id = mapped_column(VARCHAR, ForeignKey("customers.id"), nullable=False)
    customer = relationship("Customer", back_populates="reservations")
    
