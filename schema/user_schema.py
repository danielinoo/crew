from typing import List, Optional,Literal
from uuid import UUID

from pydantic import BaseModel, field_validator,EmailStr  #EmailStr fa già una validazione base,

from schema.base_schema import FindBase, ModelBaseInfo, SearchOptions #prende da base_schema
from schema.schema import AllOptional #prende lo schema generico per mettere tutti i campi opzionali


class BaseUser(BaseModel):
    email: EmailStr 
    password: str
    type_user: Literal["customer", "admin", "marketing"]
    class Config:
        orm_mode = True


#combina baseUser/con ModelBaseInfo per creare user completo
class UserSchema(ModelBaseInfo, BaseUser): ...

#cerca / filtra
class FindUser(BaseModel):
    email__eq: str
    password: str
    ...

#crea / aggiorna un user
class UpdateUser(BaseModel):
    id: Optional[UUID]
    email: Optional[EmailStr]
    password: Optional[str]
    type_user: Optional[Literal["customer", "admin", "marketing"]]
    class Config:
        orm_mode = True

#restituisce lista di utenti
class FindUserResult(BaseModel):
    founds: Optional[List[UserSchema]]
    search_options: Optional[SearchOptions]