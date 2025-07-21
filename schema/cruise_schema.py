from datetime import datetime
from typing import Literal, Optional
from uuid import UUID

from pydantic import BaseModel

from schema.itinerary_schema import BaseItinerarySchema
from schema.ship_schema import BaseShipSchema

class BaseCruiseSchema(BaseModel):

    date_start: datetime
    date_end: datetime
    type_cruise: Literal["Per famiglia e bambini", "Luna di miele tradizionale", "Per famiglia", "Luna di miele alternativa"]
    
class AllCruiseInfo(BaseCruiseSchema):
    #fetch info about ship and itinerary
    
    id: UUID
    ship: BaseShipSchema 
    itinerary: BaseItinerarySchema


    class Config:
        orm_mode = True
    ...

class CruiseCreationSchema(BaseCruiseSchema):

    ship_id: UUID 
    itinerary_id: UUID 
    
    class Config:
        orm_mode = True

class CruiseUpdateSchema(CruiseCreationSchema):

    date_start: Optional[datetime] = None
    date_end: Optional[datetime] = None
    type_cruise: Optional[Literal["Per famiglia e bambini", "Luna di miele tradizionale", "Per famiglia", "Luna di miele alternativa"]] = None
    ship_id: Optional[UUID] = None
    itinerary_id: Optional[UUID] = None
