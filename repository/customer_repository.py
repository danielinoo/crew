from typing import List
from uuid import UUID
from sqlalchemy import func
from sqlalchemy.orm import Session, selectinload, load_only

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
    

    


    def query_lite_res(self, session: Session, customer_id: UUID):
            reservations = (session.query(Reservation)
                .options(
                    selectinload(Reservation.cruise)
                        .load_only(Cruise.id, Cruise.name_cruise),
                    selectinload(Reservation.cabins)
                        .load_only(Cabin.id, Cabin.num, Cabin.ship_id, Cabin.type_cabin, Cabin.num_places, Cabin.is_enabled),
                    selectinload(Reservation.customer)
                        .load_only(Customer.id, Customer.name_customer),
                    load_only(Reservation.id, Reservation.cancelled, Reservation.cancelled_at))
                .filter(Reservation.customer_id == customer_id)
                .all()
            )
            return reservations


        
