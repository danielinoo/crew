from typing import List, Literal, Optional
from uuid import UUID
from pydantic import BaseModel


class BaseShipSchema(BaseModel):

    gradoconf: Literal["1", "2", "3", "4", "5"]

    class Config:
        orm_mode = True
        
class AllShipInfo(BaseShipSchema):
    #fetch info about cruises and cabins
    
    
    class Config:
        orm_mode = True
    ...

class ShipCreationSchema(BaseShipSchema):

    class Config:
        orm_mode = True

class ShipUpdateSchema(BaseShipSchema):
    
    gradoConf: Optional[Literal['1','2','3','4','5']]
