from sqlalchemy import VARCHAR 
from sqlalchemy.orm import Mapped, mapped_column
import datetime
from models.user import User
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Customer(User):
   
    name_costumer: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)
    surname: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)
    date_birth: Mapped[datetime.datetime] = mapped_column(datetime.datetime, nullable=False)
    address_costumer: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)

    __mapper_args__ = {
        "polymorphic_identity": "Cliente",
    }

    reservations = relationship("Cruise", back_populates="ship")