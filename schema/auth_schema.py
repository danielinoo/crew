from datetime import datetime
from typing import Literal
from pydantic import BaseModel,field_validator,EmailStr
from uuid import UUID

from schema.user_schema import UserSchema


class SignIn(BaseModel):
    email__eq: EmailStr
    password: str

    #controlli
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


class SignUp(BaseModel):
    email: EmailStr
    password: str
    type_user: Literal["Cliente", "Gestore", "Ufficio marketing"]

       #controlli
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
    type_user: Literal["Cliente", "Gestore", "Ufficio marketing"]




class SignInResponse(BaseModel):
    access_token: str
    expiration: datetime
    user_info: UserSchema