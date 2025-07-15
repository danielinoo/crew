from datetime import datetime
from typing import Literal
from pydantic import BaseModel
from uuid import UUID

from schema.user_schema import UserSchema


class SignIn(BaseModel):
    email__eq: str
    password: str


class SignUp(BaseModel):
    email: str
    password: str
    is_active: bool
    type_user: Literal["Cliente", "Gestore", "Ufficio marketing"]



class Payload(BaseModel):  

    id: str
    email: str
    type_user: Literal["Cliente", "Gestore", "Ufficio marketing"]




class SignInResponse(BaseModel):
    access_token: str
    expiration: datetime
    user_info: UserSchema