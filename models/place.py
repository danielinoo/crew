from sqlalchemy import VARCHAR, ForeignKey
from models.base_model import BaseModel
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Place(BaseModel):
    __tablename__ = "places"

    name_place: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)
    img_url: Mapped[str] = mapped_column(VARCHAR, nullable=True)

    #relazione many-to-one con 1 destination
    destination_id: Mapped[str] = mapped_column(ForeignKey("destinations.id"), nullable=False)
    destination: Mapped["Destination"] = relationship("Destination", back_populates="places", post_update=True, lazy="selectin")
