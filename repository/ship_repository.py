from fastapi import HTTPException, Response
from sqlalchemy import and_, asc, desc, or_, select
import sqlalchemy
from sqlalchemy.sql import exists
from sqlalchemy.orm import Session
from models.cab_res import CabRes
from models.cabins import Cabin
from models.reservation import Reservation
from models.ship import Ship
from repository.base_repository import BaseRepository
from repository.cruise_repository import CruiseRepository
from utility.exceptions import NotFoundError


class ShipRepository(BaseRepository[Ship]):
    def __init__(self):
        self.cruise_repository = CruiseRepository()
        super().__init__(Ship)

    # def get_available_cabins(self, session: Session, ship_id, type_cabins, cruise_id):
    #     return session.query(Cabin).join(
    #         self.model, self.model.id == Cabin.ship_id
    #         ).outerjoin(
    #         CabRes, Cabin.id == CabRes.cabin_id
    #         ).outerjoin(
    #             Reservation,
    #             CabRes.reservation_id == Reservation.id
    #         ).filter(
    #             self.model.id == ship_id,
    #             Cabin.type_cabin == type_cabins,
    #             (Reservation.id == None) | (Reservation.id != cruise_id)
    #         ).distinct().all()

    def get_available_cabins(self, session: Session, ship_id, cruise_id, type_cabin=None):
        subquery = select(1).select_from(CabRes).join(Reservation, CabRes.reservation_id == Reservation.id).where(
                CabRes.cabin_id == Cabin.id,
                Reservation.cruise_id == cruise_id
            )

        return session.query(Cabin).filter(
                Cabin.ship_id == ship_id,
                (Cabin.type_cabin == type_cabin) if type_cabin is not None else True,
                ~exists(subquery)
            ).all()
    
    def get_lowest_available_price(self, session: Session, ship_id):
        lowest = session.execute(sqlalchemy.select(sqlalchemy.func.min(Cabin.price)
            ).outerjoin(CabRes, CabRes.cabin_id == Cabin.id
            ).where(Cabin.ship_id == ship_id, CabRes.id == None)
            ).scalar()
        return round(lowest, 2)
    
    def get_highest_available_price(self, session: Session, ship_id):
        highest = session.execute(sqlalchemy.select(sqlalchemy.func.max(Cabin.price)
            ).outerjoin(CabRes, CabRes.cabin_id == Cabin.id
            ).where(Cabin.ship_id == ship_id, CabRes.id == None)
            ).scalar()
        return round(highest, 2)

    def get_cheapest_option(self, session: Session, cruise_id, cabins_options):
        cruise = self.cruise_repository.get_by_id(session, cruise_id)
        available_cabins = self.get_available_cabins(session, cruise.ship_id, cruise_id)
        somma_interna = [[session.execute(
            sqlalchemy.select(sqlalchemy.func.sum(Cabin.price)
                ).filter
                    (Cabin.num_places == key).filter(Cabin.id.in_([cabin.id for cabin in available_cabins])
                ).order_by(asc(Cabin.price)).group_by(Cabin.price).limit(elem[key])
            ).scalar() for key in elem] for elem in cabins_options]
        somma_interna = [sum((val if val else float('inf')) for val in elems) for elems in somma_interna]
        print("\n\n\n\n\n SOMMA INTERNA", somma_interna)
        lowest = min(somma_interna)
        if lowest == float('inf'):
            return None
        return round(lowest, 2)
   
    def get_most_exp_option(self, session: Session, cruise_id, cabins_options):
        cruise = self.cruise_repository.get_by_id(session, cruise_id)
        available_cabins = self.get_available_cabins(session, cruise.ship_id, cruise_id)
        somma_interna = [[session.execute(
            sqlalchemy.select(sqlalchemy.func.sum(Cabin.price)
                ).filter
                    (Cabin.num_places == key).filter(Cabin.id.in_([cabin.id for cabin in available_cabins])
                ).order_by(desc(Cabin.price)).group_by(Cabin.price).limit(elem[key])
            ).scalar() for key in elem] for elem in cabins_options]
        somma_interna = [sum((val if val else 0) for val in elems) for elems in somma_interna]
        max_price = max(somma_interna)
        if max_price == 0:
            return None
        return round(max_price, 2)

    def get_filtered_cabins(self, session: Session, ship_id, cruise_id, min_price=None, max_price=None, selected_types=None):
        check_availability = select(1).select_from(CabRes
                            ).join(Reservation, CabRes.reservation_id == Reservation.id
                            ).where(
                                CabRes.cabin_id == Cabin.id,
                                Reservation.cruise_id == cruise_id
                            )
        query = session.query(Cabin).where(
                Cabin.ship_id == ship_id,
                and_(
                    (Cabin.price >= min_price) if min_price is not None else True,
                    (Cabin.price <= max_price) if max_price is not None else True
                    ),
                    ~exists(check_availability)
                )
        if selected_types: 
            type_conditions = []
            for key, value in selected_types.items():
                if value > 0:
                    if session.execute(sqlalchemy.select(
                        sqlalchemy.func.count()
                        ).select_from(Cabin).filter(Cabin.type_cabin == key)
                        ).scalar() >= value:
                        type_conditions.append(and_(Cabin.type_cabin == key, ~exists(check_availability)))
                    else:
                        return NotFoundError("Not enough cabins available")
        if type_conditions:
            query = query.where(or_(*type_conditions))
        return query
