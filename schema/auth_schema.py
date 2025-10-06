from datetime import datetime
from typing import Literal
from pydantic import BaseModel,field_validator,EmailStr

from schema.custom_types import NonEmptyStr
from .all_schemas import NewCustomerSchema, UserSchema

class SignIn(BaseModel):
    email__eq: EmailStr
    password: str

    @field_validator("password")
    @classmethod
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError("La password deve contenere almeno 8 caratteri")
        return v

    @field_validator("email__eq")
    @classmethod
    def validate_email(cls, v):
        if not v or "@" not in v:
            raise ValueError("Email non valida")
        return v

class SignUp(NewCustomerSchema):
    email: EmailStr
    password: NonEmptyStr
    type_user: Literal["customer"] = "customer"

    @field_validator("email")
    @classmethod
    def validate_email(cls, v):
        if not v or "@" not in v:
            raise ValueError("Email non valida")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError("La password deve contenere almeno 8 caratteri")
        return v

class Payload(BaseModel):  

    id: str
    email: str
    type_user: Literal["customer", "admin", "marketing"]

class SignInResponse(BaseModel):
    access_token: str
    expiration: datetime
    user_info: UserSchema