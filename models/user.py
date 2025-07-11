from database.database_manager import Base
from sqlalchemy import UUID, VARCHAR, Enum
from sqlalchemy.orm import Mapped, mapped_column
from models.base_model import BaseModel


class User(BaseModel):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(VARCHAR(100), nullable=False, unique=True)
    password: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)
    type_user: Mapped[str] = mapped_column(Enum("Cliente", "Gestore", "Ufficio marketing", name="tipoCli"), nullable=False)

    __mapper_args__ = {
        "polymorphic_on": "type_user",
        "polymorphic_identity": "users",
    }