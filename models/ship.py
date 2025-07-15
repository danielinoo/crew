from typing import List
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.cabins import Cabin
from models.cruise import Cruise
from models.base_model import BaseModel
from sqlalchemy import Enum


class Ship(BaseModel):
    __tablename__ = "ships"

    gradoConf: Mapped[str] = mapped_column(Enum('1','2','3','4','5', name="voto"),  default=None)

    #relazione one-to-many con >1 cruise
    cruises: Mapped[List["Cruise"]] = relationship("Cruise", back_populates="ship")

    #relazione one-to-many con >1 cabin
    cabins: Mapped[List["Cabin"]] = relationship("Cabin", back_populates="ship")
    