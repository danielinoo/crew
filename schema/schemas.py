from datetime import datetime
from typing import List, Literal, Optional
from uuid import UUID

from pydantic import BaseModel

#BASE SCHEMAS

class BaseCruiseSchema(BaseModel):

    date_start: datetime
    date_end: datetime
    type_cruise: Literal["Per famiglia e bambini", "Luna di miele tradizionale", "Per famiglia", "Luna di miele alternativa"]
    
class BaseShipSchema(BaseModel):

    gradoconf: Literal["1", "2", "3", "4", "5"]
      
class BaseItinerarySchema(BaseModel):
    
    name_itinerary: str

class BaseDestinationSchema(BaseModel):

    name_destination: str
    continent: str
    type_destination: Literal["Divertente", "Romantica"]


#ALLINFO SCHEMAS
class AllCruiseInfo(BaseCruiseSchema):
    
    id: UUID
    ship: BaseShipSchema 
    itinerary: BaseItinerarySchema

    class Config:
        orm_mode = True

class AllShipInfo(BaseShipSchema):
    
    id: UUID
    cruises: List[BaseCruiseSchema]
    #cabins: List[BaseCabinSchema]
    
    class Config:
        orm_mode = True

class AllItineraryInfo(BaseItinerarySchema):

    class Config:
        orm_mode = True
    ...

class AllDestinationInfo(BaseDestinationSchema):

    class Config:
        orm_mode = True
    ...


#CREATION SCHEMAS

class CruiseCreationSchema(BaseCruiseSchema):

    ship_id: UUID 
    itinerary_id: UUID 
    
    class Config:
        orm_mode = True

class ShipCreationSchema(BaseShipSchema):

    class Config:
        orm_mode = True

class ItineraryCreationSchema(BaseItinerarySchema):

    class Config:
        orm_mode = True


class DestinationCreationSchema(BaseDestinationSchema):

    class Config:
        orm_mode = True
    ...


#UPDATE SCHEMAS

class CruiseUpdateSchema(CruiseCreationSchema):

    date_start: Optional[datetime] = None
    date_end: Optional[datetime] = None
    type_cruise: Optional[Literal["Per famiglia e bambini", "Luna di miele tradizionale", "Per famiglia", "Luna di miele alternativa"]] = None
    ship_id: Optional[UUID] = None
    itinerary_id: Optional[UUID] = None

class ShipUpdateSchema(BaseShipSchema):
    
    gradoConf: Optional[Literal['1','2','3','4','5']]

class ItineraryUpdateSchema(BaseItinerarySchema):
    
    name_itinerary: Optional[str]
    
class DestinationUpdateSchema(BaseDestinationSchema):

    name_destination: Optional[str]
    continent: Optional[str]
    type_destination: Optional[Literal["Divertente", "Romantica"]]