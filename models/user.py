from database.database_manager import Base
from sqlalchemy import UUID, VARCHAR, Enum
from sqlalchemy.orm import Mapped, mapped_column


class User(Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, nullable=False)
    email: Mapped[str] = mapped_column(VARCHAR(100), nullable=False, unique=True)
    password: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)
    type_user: Mapped[str] = mapped_column(Enum("Cliente", "Gestore", "Ufficio marketing", name="tipoCli"), nullable=False)

    __mapper_args__ = {
        "polymorphic_on": "type_user",
        "polymorphic_identity": "users",
    }