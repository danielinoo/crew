import uuid
from models.base_model import BaseModel
from sqlalchemy import UUID, VARCHAR, Enum, text
from sqlalchemy.orm import Mapped, mapped_column
from models.base_model import BaseModel


class User(BaseModel):
    __tablename__ = "users"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True,server_default=text("uuid_generate_v4()"))

    email: Mapped[str] = mapped_column(VARCHAR(100), nullable=False, unique=True)
    password: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)
    type_user: Mapped[str] = mapped_column(Enum("customer", "admin", "marketing", name="tipCli"), nullable=False)
 
    
 
