from datetime import datetime
from typing import Optional
import sqlalchemy
from sqlalchemy.orm import Session, selectinload, load_only
from models.cab_res import CabRes
from models.cabins import Cabin
from models.cruise import Cruise
from models.itinerary import Itinerary
from models.customer import Customer
from models.user import User
from models.reservation import Reservation
from models.ship import Ship
from repository.base_repository import BaseRepository
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import asc, desc

class ReservationRepository(BaseRepository[Reservation]):
    def __init__(self):
        super().__init__(Reservation)

    def get_customer_reservations(self, session: Session, customer_id):
        reservations = (session.query(self.model)
            .options(
                selectinload(Reservation.cruise)
                    .load_only(Cruise.id, Cruise.name_cruise, Cruise.date_start, Cruise.date_end, Cruise.type_cruise, Cruise.img_url, Cruise.is_enabled),
                load_only(Reservation.id, Reservation.cancelled)
            ).filter(Reservation.customer_id == customer_id)
            .all()) 
        return reservations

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
        total = session.execute(sqlalchemy.select(sqlalchemy.func.sum(CabRes.price)).where(CabRes.reservation_id == reservation_id)).scalar()
        if total is None:
            raise TypeError
        return round(total, 2)
    
    def get_reservation_details(self, session: Session, reservation_id):
        reservation = (
            session.query(Reservation)
            .options(
                selectinload(Reservation.cruise)
                    .selectinload(Cruise.ship)
                        .load_only(Ship.id, Ship.name_ship, Ship.gradoconf, Ship.is_enabled),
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
        return (session.query(Reservation)
                .options(
                    selectinload(Reservation.cruise)
                        .load_only(Cruise.id, Cruise.name_cruise),
                    selectinload(Reservation.cabins)
                        .load_only(Cabin.num_places),
                    load_only(Reservation.customer_id)
                ).filter(Reservation.is_enabled == True).all())
    
    def filter_summary(self, session: Session, column_sort: Optional[str] = None, ascending: bool = True, 
        column_search: Optional[str] = None, text: Optional[str] = None, skip: int = 0, limit: int = 100):
        query = (session.query(
            Cruise.id.label("cruise_id"),
            Cabin.num_places.label("cabin_places"),
            Cruise.name_cruise,
            Customer.id.label("customer_id"),
            User.email.label("customer_email"))
            .select_from(Reservation)
            .join(CabRes, CabRes.reservation_id == Reservation.id)
            .join(Cabin, Cabin.id == CabRes.cabin_id)
            .join(Cruise, Cruise.id == Reservation.cruise_id)
            .join(Customer, Customer.id == Reservation.customer_id)
            .join(User, User.id == Customer.id)
            .filter(Reservation.is_enabled == True))
        if column_search and text is not None:
            search_pattern = f"%{text}%"
            if column_search == "customer_email":
                query = query.filter(User.email.ilike(search_pattern))
            elif hasattr(Reservation, column_search):
                query = query.filter(getattr(Reservation, column_search).ilike(search_pattern))
            else:
                raise ValueError(f"Column '{column_search}' not found for search")
        if column_sort:
            if column_sort == "customer_email":
                sort_attr = User.email
            elif hasattr(Reservation, column_sort):
                sort_attr = getattr(Reservation, column_sort)
            elif hasattr(Cruise, column_sort):
                sort_attr = getattr(Cruise, column_sort)
            else:
                raise ValueError(f"Cannot sort by column '{column_sort}'")
            order_func = asc if ascending else desc
            query = query.order_by(order_func(sort_attr))
        query = query.offset(skip).limit(limit)
        return query.all()

        query = (session.query(Reservation, User.email).join(User, User.id == Reservation.customer_id)
                .options(
                    selectinload(Reservation.cruise)
                        .load_only(Cruise.id, Cruise.name_cruise),
                    selectinload(Reservation.cabins)
                        .load_only(Cabin.num_places),
                    load_only(Reservation.customer_id)
                ).filter(Reservation.is_enabled == True).all())
        

        query = (
            session.query(Reservation)
            .join(User, User.id == Reservation.customer_id)  # Join for filtering/sorting
            .join(Cruise, Cruise.id == Reservation.cruise_id)  # Needed for sorting Cruise fields
            .options(
                selectinload(Reservation.cruise).load_only(Cruise.id, Cruise.name_cruise),
                selectinload(Reservation.cabins).load_only(Cabin.num_places),
                load_only(Reservation.customer_id, Reservation.cruise_id, Reservation.id)
            )
            .filter(Reservation.is_enabled == True)
            )
