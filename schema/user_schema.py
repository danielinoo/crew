from typing import List, Optional,Literal

from pydantic import BaseModel

from schema.base_schema import FindBase, ModelBaseInfo, SearchOptions #prende da base_schema
from schema.schema import AllOptional #prende lo schema generico per mettere tutti i campi opzionali


class BaseUser(BaseModel):
    email: str
    password: str
    type_user: Literal["Cliente", "Gestore", "Ufficio marketing"]

    class Config:
        orm_mode = True


class BaseUserWithPassword(BaseUser):
    password: str

#combina baseUser/con ModelBaseInfo per creare user completo
class UserSchema(ModelBaseInfo, BaseUser): ...

#cerca / filtra
class FindUser(BaseModel):
    email__eq: str
    password: str
    ...

#crea / aggiorna un user
class UpsertUser(BaseUser): ...

#restituisce lista di utenti
class FindUserResult(BaseModel):
    founds: Optional[List[UserSchema]]
    search_options: Optional[SearchOptions]