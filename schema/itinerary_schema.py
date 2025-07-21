from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel


class BaseItinerarySchema(BaseModel):
    
    name_itinerary: str

class AllItineraryInfo(BaseItinerarySchema):

    class Config:
        orm_mode = True
    ...

class ItineraryCreationSchema(BaseItinerarySchema):

    

    class Config:
        orm_mode = True

class ItineraryUpdateSchema(BaseItinerarySchema):
    
    name_itinerary: Optional[str]

