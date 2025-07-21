# schema/cabin_schema.py
from typing import Literal
from pydantic import BaseModel
from schema.base_schema import ModelBaseInfo
from uuid import UUID




#per input
class NewCabinSchema(BaseModel):
    ship_id : UUID
    type_cabin: Literal['singola', 'doppia', 'famigliare']
    num_places: int


#collegamento al db
class CabinDB(NewCabinSchema,  ModelBaseInfo):
    id: UUID