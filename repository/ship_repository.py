from sqlalchemy import select
import sqlalchemy
from sqlalchemy.sql import exists
from sqlalchemy.orm import Session
from models.cab_res import CabRes
from models.cabins import Cabin
from models.reservation import Reservation
from models.ship import Ship
from repository.base_repository import BaseRepository


class ShipRepository(BaseRepository[Ship]):
    def __init__(self):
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

    def get_available_cabins(self, session: Session, ship_id, type_cabin, cruise_id):
        subquery = select(1).select_from(CabRes).join(Reservation, CabRes.reservation_id == Reservation.id).where(
                CabRes.cabin_id == Cabin.id,
                Reservation.cruise_id == cruise_id
            )

        return session.query(Cabin).filter(
                Cabin.ship_id == ship_id,
                Cabin.type_cabin == type_cabin,
                ~exists(subquery)
            ).all()
    
    def get_lowest_available_price(self, session: Session, ship_id):
        return session.execute(sqlalchemy.select(sqlalchemy.func.min(Cabin.price)
            ).outerjoin(CabRes, CabRes.cabin_id == Cabin.id
            ).where(Cabin.ship_id == ship_id, CabRes.id == None)
            ).scalar()