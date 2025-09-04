from datetime import datetime
from typing import List
import sqlalchemy
from sqlalchemy.orm import Session, selectinload, load_only
from models.cab_res import CabRes
from models.cabins import Cabin
from models.cruise import Cruise
from models.itinerary import Itinerary
from  models.customer import Customer
from  models.user import User
from models.reservation import Reservation
from models.ship import Ship
from repository.base_repository import BaseRepository
from sqlalchemy.exc import SQLAlchemyError

from schema.all_schemas import CustomerReservationInfo

from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError


class ReservationRepository(BaseRepository[Reservation]):
    def __init__(self):
        super().__init__(Reservation)

    def get_customer_reservations(self, session: Session, customer_id):
        records = session.query(self.model.id, Cruise, CabRes.price, self.model.cancelled, self.model.is_enabled).join(
            Cruise, self.model.cruise_id == Cruise.id
        ).join(
            CabRes, self.model.id == CabRes.reservation_id
        ).filter(
            self.model.customer_id == customer_id
        ).all()
        return records    

    def cancel_reservation(self, session: Session, reservation_id) -> bool:
        try:
            db_obj = self.get_by_id(session, reservation_id)
            if db_obj:
                db_obj.cancelled = True
                db_obj.cancelled_at = datetime.now()
                session.commit()
                session.refresh(db_obj)
                return True
            else:
                return False  
        except SQLAlchemyError:
            session.rollback()
            return False  

        
    def get_total_price(self, session: Session, reservation_id):
        return session.execute(sqlalchemy.select(sqlalchemy.func.sum(CabRes.price)).where(CabRes.reservation_id == reservation_id)).scalar()
    
    def get_reservation_details(self, session: Session, reservation_id):
        reservation = (
            session.query(Reservation)
            .options(
                selectinload(Reservation.cruise)
                    .selectinload(Cruise.ship)
                    .load_only(Ship.id, Ship.name_ship, Ship.gradoconf),
                selectinload(Reservation.cruise)
                    .selectinload(Cruise.itinerary)
                    .load_only(Itinerary.name_itinerary),
                selectinload(Reservation.cabins)
                    .load_only(Cabin.id, Cabin.num, Cabin.type_cabin),
                load_only(Reservation.id)
            )
            .filter(Reservation.id == reservation_id)
            .first()
        )
        if not reservation:
            raise ValueError("Reservation not found.")
        return reservation
    
    def get_reservation_summary(self, session: Session):
        results = (
            session.query(
                Cruise.id.label("cruise_id"),
                Cabin.num_places.label("cabin_places"),
                Cruise.name_cruise,
                Customer.id.label("customer_id"),
                User.email
            )
            .select_from(Reservation)
            .join(CabRes, CabRes.reservation_id == Reservation.id)
            .join(Cabin, Cabin.id == CabRes.cabin_id)
            .join(Cruise, Cruise.id == Reservation.cruise_id)
            .join(Customer, Customer.id == Reservation.customer_id)
            .join(User, User.id == Customer.id)  # join su chiave comune id
            .filter(Reservation.is_enabled == True)
            .all()
        )
        return results
