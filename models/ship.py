from models.base_model import BaseModel
from sqlalchemy import UUID, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship


class Ship(BaseModel):
    __tablename__ = "ships"

    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, nullable=False)
    gradoConf: Mapped[str] = mapped_column(Enum('1','2','3','4','5', name="voto"),  default=None)

    cruises = relationship("Cruise", back_populates="ship")
    cabins = relationship("Cabin", back_populates="ship")
    