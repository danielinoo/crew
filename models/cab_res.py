import uuid
from sqlalchemy import UUID, Boolean, Double, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from models.base_model import Base

class CabRes(Base):
    __tablename__ = "cab_res"

    id: Mapped[UUID] = mapped_column(UUID, primary_key=True, default=uuid.uuid4)
    price: Mapped[float] = mapped_column(Double, nullable=False)
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=True)

    #relazione many-to-one con 1 cruise e 1 reservation
    cabin_id: Mapped[str] = mapped_column(ForeignKey("cabins.id"), nullable=False) 
    cabin: Mapped["Cabin"] = relationship("Cabin", back_populates="reservation_associations",post_update=True,  lazy="selectin")

    reservation_id: Mapped[str] = mapped_column(ForeignKey("reservations.id"), nullable=False)
    reservation: Mapped["Reservation"] = relationship("Reservation", back_populates="cabin_associations",post_update=True,  lazy="selectin")

