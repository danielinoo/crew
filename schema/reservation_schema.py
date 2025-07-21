
from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime,timezone,UTC
from schema.base_schema import ModelBaseInfo


#questo collegato al DB
class ReservationDB(BaseModel,ModelBaseInfo):
    istante: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    num_places : int
    cruise_id: UUID
    customer_id: UUID


#per input
class ReservationSchema(BaseModel):
    instante = datetime.now()
    num_places : int
    cruise_id: UUID
    customer_id: UUID
    