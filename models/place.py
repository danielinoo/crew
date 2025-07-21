from sqlalchemy import VARCHAR, ForeignKey

from models.base_model import BaseModel
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.destination import Destination

class Place(BaseModel):
    __tablename__ = "places"

    name_place: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)

    #relazione many-to-one con 1 destination
    # destination_id: Mapped[str] = mapped_column(ForeignKey("destination.id"), nullable=False)
    # destination: Mapped["Destination"] = relationship("Destination", back_populates="places", post_update=True, lazy="joined")
