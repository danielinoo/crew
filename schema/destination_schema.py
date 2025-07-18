from typing import List, Literal, Optional
from uuid import UUID

from pydantic import BaseModel


class BaseDestinationSchema(BaseModel):

    name_destination: str
    continent: str
    type_destination: Literal["Divertente", "Romantica"]

class AllDestinationInfo(BaseDestinationSchema):

    class Config:
        orm_mode = True
    ...

class DestinationCreationSchema(BaseDestinationSchema):

    places: List[UUID]

    class Config:
        orm_mode = True
    
class DestinationUpdateSchema(BaseDestinationSchema):

    name_destination: Optional[str]
    continent: Optional[str]
    type_destination: Optional[Literal["Divertente", "Romantica"]]