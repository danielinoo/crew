from typing import List

from sqlalchemy import UUID
from schema.all_schemas import ReservationSummarySchema
from models.cab_res import CabRes
from models.cabins import Cabin
from models.reservation import Reservation
from repository.reservation_repository import ReservationRepository
from service.base_service import BaseService
from service.auth_service import AuthService
from database.database_manager import db_manager
from sqlalchemy.orm import joinedload

user_ser = AuthService()
reservation_repo = ReservationRepository()

class ReservationService(BaseService):
    def __init__(self):
        self.reservation_repository = ReservationRepository()
        super().__init__(self.reservation_repository)

    def create_cab_res(self, reservation_id, available_cabins: List[Cabin]):
        #creo ogg reservation con associate le cabine
        #salvo res.
        with db_manager.get_session() as session:
            reservation = session.get(Reservation, reservation_id)


            selected_cabins = available_cabins[:reservation.num_places]
            for cabin in selected_cabins:
                association = CabRes(
                    cabin_id = cabin.id,
                    reservation_id = reservation.id,
                    price = cabin.price
                )
                session.add(association)
                
            session.commit()
            session.refresh(reservation)
            return reservation
    
    def get_reservation_summary(self):
        with db_manager.get_session() as session:
            reservations: List[Reservation]= reservation_repo.get_reservation_summary(session)
            result = []
            for res in reservations:
                reservation_id, cabin_places, cruise_name, customer_email = res

                result.append(ReservationSummarySchema(
                    reservation_id=reservation_id,
                    customer_email=customer_email,
                    num_place=cabin_places,
                    cruise_name=cruise_name
                ))


            return result

        

    def cancel_reservation(self, reservation_id: UUID):
        with db_manager.get_session() as session:
            return self.reservation_repository.cancel_reservation(session, reservation_id)       
