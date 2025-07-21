
from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime,timezone,UTC


#questo collegato al model
class BaseReservationSchema(BaseModel):
    istante: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    num_places : int
    cruise_id: UUID
    customer_id: UUID



# class ReservationSchema(BaseModel):
#     instante = datetime.now()
#     num_places : int
#     cruise_id: UUID
#     customer_id: UUID
    