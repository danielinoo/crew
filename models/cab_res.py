import datetime
from sqlalchemy import DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base_model import BaseModel
from models.cabins import Cabin
from models.reservation import Reservation

class CabRes(BaseModel):
    __tablename__ = "cab_res"

    #relazione many-to-one con 1 cruise e 1 reservation
    # cabin_id: Mapped[str] = mapped_column(ForeignKey("cabins.id"), nullable=False) 
    # cabin: Mapped["Cabin"] = relationship("Cabin", back_populates="cab_res",post_update=True, lazy="joined")

    # reservation_id: Mapped[str] = mapped_column(ForeignKey("reservations.id"), nullable=False)
    # reservation: Mapped["Reservation"] = relationship("Reservation", back_populates="cab_res",post_update=True, lazy="joined")

