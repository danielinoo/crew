from database.database_manager import Base
from sqlalchemy import TIMESTAMP, UUID, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Reservation(Base):
    __tablename__ = "reservations"

    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, nullable=False)
    istante: Mapped[TIMESTAMP] = mapped_column(TIMESTAMP)