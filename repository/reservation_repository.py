from datetime import datetime
from typing import Optional
from uuid import UUID
import sqlalchemy
from sqlalchemy.orm import Session, selectinload, load_only, joinedload, with_loader_criteria
from models.cab_res import CabRes
from models.cabins import Cabin
from models.cruise import Cruise
from models.customer import Customer
from models.destination import Destination
from models.itinerary import Itinerary
from models.user import User
from models.reservation import Reservation
from models.ship import Ship
from repository.base_repository import BaseRepository
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import and_, asc, desc, func, or_, select

class ReservationRepository(BaseRepository[Reservation]):
    def __init__(self):
        super().__init__(Reservation)

    def get_customer_reservations(self, session: Session, customer_id: UUID):
        reservations = (session.query(self.model)
            .options(
                selectinload(Reservation.cruise)
                    .load_only(Cruise.id, Cruise.name_cruise, Cruise.date_start, Cruise.date_end, Cruise.type_cruise, Cruise.img_url, Cruise.is_enabled),
                load_only(Reservation.id, Reservation.cancelled)
            ).filter(Reservation.customer_id == customer_id)
            .all()) 
        return reservations

    def cancel_reservation(self, session: Session, reservation_id: UUID) -> bool:
        try:
            db_obj = self.get_by_id(session, reservation_id)
            if db_obj:
                cabin_associations = session.query(CabRes).filter(CabRes.reservation_id == reservation_id).all()
                for cabres in cabin_associations:
                    cabres.is_enabled = False
                db_obj.cancelled = True
                db_obj.cancelled_at = datetime.now()
                db_obj.is_enabled = False
                session.commit()
                session.refresh(db_obj)
                return db_obj
            else:
                return False  
        except SQLAlchemyError as e:
            session.rollback()
            raise e  
        
    def get_total_price(self, session: Session, reservation_id: UUID):
        total = session.execute(sqlalchemy.select(sqlalchemy.func.sum(CabRes.price)).where(CabRes.reservation_id == reservation_id)).scalar()
        if total is None: raise TypeError
        return round(total, 2)
    
    def get_reservation_details(self, session: Session, reservation_id: UUID):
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
        if not reservation: raise ValueError("Reservation not found.")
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
    
    def filter_summary(
        self,
        session: Session,
        column_sort: Optional[str] = None,
        order: Optional[str] = "asc",
        column_search: Optional[str] = None,
        text: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ):
        query = (
            session.query(Reservation)
            .join(User, User.id == Reservation.customer_id)
            .join(Cruise, Cruise.id == Reservation.cruise_id)
            .options(
                selectinload(Reservation.cruise).load_only(Cruise.id, Cruise.name_cruise),
                selectinload(Reservation.cabins).load_only(Cabin.num_places),
                load_only(Reservation.customer_id, Reservation.cruise_id, Reservation.id)
            )
            .filter(Reservation.is_enabled == True)
        )
        if column_search and text is not None:
            search_pattern = f"%{text}%"
            if column_search == "customer_email":
                query = query.filter(User.email.ilike(search_pattern))
            elif hasattr(Reservation, column_search):
                query = query.filter(getattr(Reservation, column_search).ilike(search_pattern))
            elif hasattr(Cruise, column_search):
                query = query.filter(getattr(Cruise, column_search).ilike(search_pattern))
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
            is_ascending = order.lower() == "asc"
            query = query.order_by(asc(sort_attr) if is_ascending else desc(sort_attr))

        query = query.offset(skip).limit(limit)
        return query.all()

    def create_cab_res(self, session: Session, reservation_id: UUID, cabin_id: UUID):
        cabin_price = session.execute(sqlalchemy.select(Cabin.price).filter(Cabin.id == cabin_id)).first()
        association = CabRes(
            cabin_id = cabin_id,
            reservation_id = reservation_id,
            price = cabin_price[0]
        )
        session.add(association)  
        session.commit()
        session.refresh(association)
        return association
    
    def logged_customer_res_count(self, session: Session, customer_id: UUID):
        return session.query(func.count(self.model.id).filter(self.model.customer_id == customer_id)).scalar()

    def filter_reservations(
        self, 
        session: Session, 
        customer_id: UUID, 
        column_sort: Optional[str] = None, 
        ascending: bool = True, 
        skip: int = 0, 
        limit: int = 100
    ):
        query = (
            session.query(self.model)
            .join(Cruise, self.model.cruise_id == Cruise.id)
            .options(joinedload(self.model.cruise))  
            .filter(self.model.customer_id == customer_id)
        )
        if column_sort:
            sort_attr = getattr(Cruise, column_sort)  
            order_func = asc if ascending else desc
            query = query.order_by(order_func(sort_attr))
        query = query.offset(skip).limit(limit)
        return query.all()
    
    def get_cabin_price(self, session: Session, res_id: UUID):
        total = session.execute(sqlalchemy.select(CabRes.price).where(CabRes.reservation_id == res_id)).scalar()
        if total is None: raise TypeError
        return round(total, 2)
    
    def check_availability(self, session: Session, cab_id: UUID, cruise_id: UUID):
        query = (session.query(CabRes)
            .options(
                selectinload(CabRes.reservation)
                    .load_only(Reservation.cruise_id),
                with_loader_criteria(Reservation, Reservation.cruise_id == cruise_id)
            ).filter(CabRes.cabin_id == cab_id, CabRes.is_enabled == True)).all()
        if not query: return True
        return False

    def get_list_marketing(self, session: Session, skip: int = 0, limit: int = 12):
        query = (
            session.query(
                Reservation.id.label("reservation_id"),
                User.email.label("customer_email"),
                Cruise.name_cruise.label("name_cruise"),
                func.array_agg(Cabin.num).label("cabins"),
                Reservation.cancelled.label("cancelled"),
                func.sum(CabRes.price).label("price")
            )
            .join(Customer, Customer.id == Reservation.customer_id)
            .join(User, User.id == Customer.id)
            .join(Cruise, Cruise.id == Reservation.cruise_id)
            .join(CabRes, CabRes.reservation_id == Reservation.id)
            .join(Cabin, Cabin.id == CabRes.cabin_id)
            
            .group_by(
                Reservation.id,
                User.email,
                Cruise.name_cruise,
                Reservation.cancelled
            )
        )

        total_count = session.query(func.count(Reservation.id)).scalar()
        query = query.offset(skip).limit(limit)

        results = query.all()
        return {
            "results": results,
            "total": total_count}
    
    def filter_list_marketing(self, session: Session, cruise_id: UUID, skip: int = 0, limit: int = 9):
        query = (
            session.query(
                Reservation.id.label("reservation_id"),
                User.email.label("customer_email"),
                Cruise.name_cruise.label("name_cruise"),
                func.array_agg(Cabin.num).label("cabins"),
                Reservation.cancelled.label("cancelled"),
                func.sum(CabRes.price).label("price")
            ).filter(Reservation.cruise_id == cruise_id)
            .join(Customer, Customer.id == Reservation.customer_id)
            .join(User, User.id == Customer.id)
            .join(Cruise, Cruise.id == Reservation.cruise_id)
            .join(CabRes, CabRes.reservation_id == Reservation.id)
            .join(Cabin, Cabin.id == CabRes.cabin_id)
            
            .group_by(
                Reservation.id,
                User.email,
                Cruise.name_cruise,
                Reservation.cancelled
            )
        )

        total_count = session.query(func.count(Reservation.id)).filter(Reservation.cruise_id == cruise_id).scalar()
        query = query.offset(skip).limit(limit)

        results = query.all()
        return {
            "results": results,
            "total": total_count}


    # def get_reservation_stats_query(self, session: Session):
    #     query = (
    #         session.query(
    #             # Crociere
    #             Cruise.id.label("cruise_id"),
    #             Cruise.name_cruise.label("name_cruise"),
    #             Cruise.date_start.label("cruise_date"),
    #             func.count(func.distinct(Reservation.id)).label("count_cruise_reservations"),
    #             # Itinerari
    #             Itinerary.id.label("itinerary_id"),
    #             Itinerary.name_itinerary.label("itinerary_name"),
    #             func.count(func.distinct(Reservation.id)).label("count_itinerary_reservations"),

    #             # Destinazioni
    #             Destination.type_destination.label("destination_type"),
    #             func.count(func.distinct(Reservation.id)).label("count_destination_reservations"),
    #         )
    #         .join(Reservation, Reservation.cruise_id == Cruise.id)
    #         .join(Itinerary, Itinerary.id == Cruise.itinerary_id)
    #         .join(DepArr, DepArr.cruise_id == Cruise.id)
    #         .join(Destination, Destination.id == DepArr.destination_id)
            
    #         .group_by(
    #             Cruise.id,
    #             Cruise.name_cruise,
    #             Cruise.date_start,
    #             Itinerary.id,
    #             Itinerary.name_itinerary,
    #             Destination.type_destination
    #         )
    #     )

    #     return query.all()

    def get_cabin_reservations(self, session: Session, cruise_id: UUID):
        cruise = (
            session.query(Cruise)
            .filter(Cruise.id == cruise_id)
            .first()
        )
        if not cruise:
            return None

        # Tutte le cabine della crociera
        cabins = (
            session.query(Cabin)
            .filter(Cabin.ship_id == cruise.ship_id)
            .all()
        )

        # Cabine prenotate per quella crociera
        booked_cabins = (
            session.query(Cabin.id)
            .join(CabRes, CabRes.cabin_id == Cabin.id)
            .join(Reservation, Reservation.id == CabRes.reservation_id)
            .join(Cruise, Cruise.id == Reservation.cruise_id) 
            .filter(
                and_(
                    Cruise.id == cruise_id,
                    or_(Reservation.cancelled == False, Reservation.cancelled.is_(None))
                )
            )
            .all()
        )

        booked_ids = {c.id for c in booked_cabins}

        cabin_list = [
            {
                "id": c.id,
                "num": c.num,
                "available": (c.id not in booked_ids),
                "type_cabin": c.type_cabin
            }
            for c in cabins
        ]

        return {
            "name_cruise": cruise.name_cruise,
            "cruise_id": cruise.id,
            "cabins": cabin_list
        }
    
    def get_reservation_stats_query(self, session: Session):
        return (session.query(Itinerary)
            .options(
                selectinload(Itinerary.cruises)
                    .load_only(Cruise.id, Cruise.name_cruise, Cruise.date_start,Cruise.itinerary_id)
                    .selectinload(Cruise.reservations)
                        .load_only(Reservation.id),
                load_only(Itinerary.id, Itinerary.name_itinerary)
            ).all()
        )
    
    def get_destination_type_reservations(self, session: Session, type_dest: str):
        return (session.scalar(select(func.count())
            .select_from(Reservation)
            .filter(Reservation.cruise.has(
                Cruise.itinerary.has(
                    Itinerary.destinations.any(Destination.type_destination == type_dest)
                )
            ))
        ))