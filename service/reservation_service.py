from typing import List
from models.cab_res import CabRes
from models.cabins import Cabin
from models.reservation import Reservation
from repository.reservation_repository import ReservationRepository
from service.base_service import BaseService
from database.database_manager import db_manager

class ReservationService(BaseService):
    def __init__(self):
        self.reservation_repository = ReservationRepository()
        super().__init__(self.reservation_repository)

    def create_cab_res(self, reservation_id, available_cabins: List[Cabin]):
        #creo ogg reservation con associate le cabine
        #salvo res.
        with db_manager.get_session() as session:
            reservation = session.get(Reservation, reservation_id)
            print(f"\n\n\n\n\n\n\n\n\n\n RESERVATION {reservation} \n\n\n\n\n\n\n\n\n")

            selected_cabins = available_cabins[:reservation.num_places]
            print(f"\n\n\n\n\n\n\n\n\n\n PRIMO FOR DENTRO RESERVATION SERVICE \n\n\n\n\n\n\n\n\n")
            for cabin in selected_cabins:
                association = CabRes(
                    cabin_id = cabin.id,
                    reservation_id = reservation.id
                )
                session.add(association)
                print(f"\n\n\n\n\n\n\n\n\n\n\n\n\n\n ASSOCIATION OBJ cabin_id: {association.cabin_id}, reservation_id: {association.reservation_id} \n\n\n\n\n\n\n\n\n\n\n")
            session.commit()
            session.refresh(reservation)
            return reservation