from typing import List
from sqlalchemy.orm import Mapped, mapped_column, relationship


from models.base_model import BaseModel
from sqlalchemy import VARCHAR, Enum

class Ship(BaseModel):
    __tablename__ = "ships"
    name_ship: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)
    gradoconf: Mapped[str] = mapped_column(Enum('1','2','3','4','5', name="voto"),  default=None)

    #relazione one-to-many con >1 cruise
    cruises: Mapped[List["Cruise"]] = relationship("Cruise", back_populates="ship", post_update=True, lazy="joined")

    #relazione one-to-many con >1 cabin
    cabins: Mapped[List["Cabin"]] = relationship(back_populates="ship", post_update=True) #, lazy="joined")  --> si blocca qua
    