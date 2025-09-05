from sqlalchemy import asc, desc, select
import sqlalchemy
from sqlalchemy.sql import exists
from sqlalchemy.orm import Session
from models.cab_res import CabRes
from models.cabins import Cabin
from models.reservation import Reservation
from models.ship import Ship
from repository.base_repository import BaseRepository
from repository.cruise_repository import CruiseRepository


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
            sqlalchemy.select(
                sqlalchemy.func.sum(Cabin.price)).filter
                    (Cabin.num_places == key).filter(Cabin.id.in_([cabin.id for cabin in available_cabins])
                    ).order_by(asc(Cabin.price)).group_by(Cabin.price).limit(elem[key])
            ).scalar() for key in elem] for elem in cabins_options]
        somma_interna = [sum((val if val else float('inf')) for val in elems) for elems in somma_interna]
        lowest = min(somma_interna)
        return round(lowest, 2)
   
    def get_most_exp_option(self, session: Session, cruise_id, cabins_options):
        cruise = self.cruise_repository.get_by_id(session, cruise_id)
        available_cabins = self.get_available_cabins(session, cruise.ship_id, cruise_id)
        somma_interna = [[session.execute(
            sqlalchemy.select(
                sqlalchemy.func.sum(Cabin.price)).filter
                    (Cabin.num_places == key).filter(Cabin.id.in_([cabin.id for cabin in available_cabins])
                    ).order_by(desc(Cabin.price)).group_by(Cabin.price).limit(elem[key])
            ).scalar() for key in elem] for elem in cabins_options]
        somma_interna = [sum((val if val else 0) for val in elems) for elems in somma_interna]
        max_price = max(somma_interna)
        return round(max_price, 2)

    def get_filtered_cabins(self, session: Session, ship_id, cruise_id, singola, doppia, famigliare, min_price=None, max_price=None):
        subquery = select(1).select_from(CabRes).join(Reservation, CabRes.reservation_id == Reservation.id).where(
                CabRes.cabin_id == Cabin.id,
                Reservation.cruise_id == cruise_id
            )
        cabin_type_filters = []
        if singola > 0:
            cabin_type_filters.append(Cabin.type_cabin == 'singola')
        if doppia > 0:
            cabin_type_filters.append(Cabin.type_cabin == 'doppia')
        if famigliare > 0:
            cabin_type_filters.append(Cabin.type_cabin == 'famigliare')
        available_cabins = session.query(Cabin).where(
                Cabin.ship_id == ship_id,
                *cabin_type_filters,
                (Cabin.price >= min_price) if min_price is not None else True,
                (Cabin.price <= max_price) if max_price is not None else True,
                ~exists(subquery)
            ).all()
        return available_cabins