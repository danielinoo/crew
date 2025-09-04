from typing import List
from uuid import UUID
from sqlalchemy import func
from sqlalchemy.orm import Session

from models.cab_res import CabRes
from models.cabins import Cabin
from models.customer import Customer
from models.reservation import Reservation
from models.cruise import Cruise
from repository.base_repository  import BaseRepository
from schema.all_schemas import CustomerReservationInfo

class CustomerRepository(BaseRepository[Customer]):

    def __init__(self):
        super().__init__(Customer) 
    

    #


    def query_lite_res(self, session: Session, input_id: UUID):

        res = (
            session.query(
                Customer.id.label("customer_id"),
                Customer.name_customer,
                Reservation.id.label("reservation_id"),
                func.coalesce(Reservation.cancelled, False).label("cancelled"),
                Reservation.cancelled_at.label("cancelled_at"),  # None rimane None
                Cruise.name_cruise,
                Cruise.id.label("cruise_id"),
                Cabin.num.label("cabin_name"),
                Cabin.id.label("cabin_id"), 
                Reservation.num_places.label("num_place"),
            )
            .join(Reservation, Customer.id == Reservation.customer_id)
            .join(Cruise, Reservation.cruise_id == Cruise.id)
            .join(CabRes, Reservation.id == CabRes.reservation_id)
            .join(Cabin, CabRes.cabin_id == Cabin.id)
            .filter(Customer.id == input_id)
            .all()
        )
        result_json: List[dict] = []
        for row in res:
            result_json.append({
                "customer_id": str(row.customer_id),
                "name_customer": row.name_customer,
                "reservation_id": str(row.reservation_id),
                "cancelled": bool(row.cancelled),
                "cancelled_at": row.cancelled_at.isoformat() if row.cancelled_at else None,
                "name_cruise": row.name_cruise,
                "cruise_id": str(row.cruise_id),
                "cabin_name": row.cabin_name,
                "cabin_id": str(row.cabin_id),  
                "num_place": row.num_place
            })

        return result_json



        
