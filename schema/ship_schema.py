from typing import List, Literal
from uuid import UUID
from pydantic import BaseModel


class BaseShipSchema(BaseModel):

    gradoConf: Literal["1", "2", "3", "4", "5"]

class AllShipInfo(BaseShipSchema):
    #fetch info about cruises and cabins
    
    
    class Config:
        orm_mode = True
    ...

class ShipCreationSchema(BaseShipSchema):

    cruises: List[UUID]
    cabins: List[UUID]