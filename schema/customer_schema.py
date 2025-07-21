from datetime import datetime,date
from typing import Literal, Optional
from uuid import UUID

from pydantic import BaseModel, Field
from schema.base_schema import ModelBaseInfo
from schema.user_schema import UserSchema

# from pydantic import BaseModel

#classe con tutti i dati del customer (erditati da User) con email, password, type_user
class TotalCustomerSchema(UserSchema):

    name_customer: str
    surname : str
    date_birth : date
    address_customer: str
    

    
    class Config:
        orm_mode = True
    ...


class CustomerUpdateSchema(UserSchema):
    
    name_customer: Optional[str]
    surname :  Optional[str]
    date_birth :  Optional[date]
    address_customer:  Optional[str]

    class Config:
        orm_mode = True


#schema che prende l input dell utente
class NewCustomerSchema(BaseModel):
    name_customer: str
    surname : str
    date_birth : date
    address_customer: str


#prende il customer dell input e lo imposta per il DB (con i dati dello user e del BaseModel) 
class CustomerDB(NewCustomerSchema, ModelBaseInfo):
    id : UUID