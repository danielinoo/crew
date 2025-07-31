from sqlalchemy.orm import Session
from models.cabins import Cabin
from  models.cruise import Cruise
from  models.customer import Customer
from  models.user import User
from models.cab_res import CabRes
from models.reservation import Reservation
from repository.base_repository import BaseRepository
from database.database_manager import db_manager

class ReservationRepository(BaseRepository[Reservation]):
    def __init__(self):
        super().__init__(Reservation)

    
    def get_reservation_summary(self, session: Session):
        results = (
            session.query(
                Reservation.id.label("reservation_id"),
                Cabin.num_places.label("cabin_places"),
                Cruise.name_cruise,
                User.email
            )
            .join(CabRes, CabRes.reservation_id == Reservation.id)
            .join(Cabin, Cabin.id == CabRes.cabin_id)
            .join(Cruise, Cruise.id == Reservation.cruise_id)
            .join(Customer, Customer.id == Reservation.customer_id)
            .join(User, User.id == Customer.id)  # join su chiave comune id
            .filter(Reservation.is_enabled == True)
            .all()
        )
        return results
