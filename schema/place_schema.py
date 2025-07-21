from pydantic import BaseModel
from uuid import UUID
from schema.base_schema import ModelBaseInfo

#per input
class PlaceBaseSchema(BaseModel):
    name_place: str
    destination_id : UUID

#collegamento al db
class PlaceBaseModel(BaseModel,ModelBaseInfo ):
    name_place: str
    destination_id : UUID

