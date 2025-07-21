from pydantic import BaseModel
from uuid import UUID

class PlaceBaseSchema(BaseModel):
    name_place: str
    destination_id : UUID
