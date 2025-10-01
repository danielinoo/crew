from typing import List

from sqlalchemy import UUID
from schema.all_schemas import FilterInput, ReservationDetailsSchema, ReservationSummarySchema
from models.cab_res import CabRes
from models.cabins import Cabin
from models.reservation import Reservation
from repository.reservation_repository import ReservationRepository
from service.base_service import BaseService
from service.auth_service import AuthService
from database.database_manager import db_manager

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
                cruise_id, cabin_places, cruise_name,  customer_id, customer_email = res

                result.append(ReservationSummarySchema(
                    cruise_id=cruise_id,
                    customer_email=customer_email,
                    num_place=cabin_places,
                    cruise_name=cruise_name,
                    customer_id=customer_id
                ))


            return result   

    def cancel_reservation(self, reservation_id: UUID):
        with db_manager.get_session() as session:
            return self.reservation_repository.cancel_reservation(session, reservation_id)       
        
    def get_reservation_details(self, reservation_id: UUID):
        with db_manager.get_session() as session:
            reservation_data = self.reservation_repository.get_reservation_details(session, reservation_id)
            total_price = self.reservation_repository.get_total_price(session, reservation_id)
            if reservation_data.cancelled == True:
                status = "Cancelled"
            else:
                status = "Active"
        return ReservationDetailsSchema.model_validate({
            "id": str(reservation_data.id),
            "cruise": {
                "id": reservation_data.cruise.id,
                "name_cruise": reservation_data.cruise.name_cruise,
                "date_start": reservation_data.cruise.date_start,
                "date_end": reservation_data.cruise.date_end,
                "type_cruise": reservation_data.cruise.type_cruise,
                "img_url": reservation_data.cruise.img_url,
                "is_enabled": reservation_data.cruise.is_enabled,
            },
            "price": round(total_price, 2),
            "status": status,
            "ship": {
                "id": reservation_data.cruise.ship.id,
                "name_ship": reservation_data.cruise.ship.name_ship,
                "gradoconf": reservation_data.cruise.ship.gradoconf,
                "is_enabled": reservation_data.cruise.ship.is_enabled
            },
            "itinerary_id": reservation_data.cruise.itinerary.id,
            "itinerary_name": reservation_data.cruise.itinerary.name_itinerary, 
            "cabins": [
                {
                    "id": str(cabin.id),
                    "num": cabin.num,
                    "type_cabin": cabin.type_cabin
                }
                for cabin in reservation_data.cabins
            ] 
        })
    
    def filter_summary(self, filters : FilterInput) -> List[ReservationSummarySchema]:
        with db_manager.get_session() as session:
            reservations = self.reservation_repository.filter_summary(session=session,column_search= filters.column_search,text= filters.text, column_sort = filters.column_sort, ascending = filters.order)
            result: List[ReservationSummarySchema] = []

            for res in reservations:
                cruise_id, cabin_places, cruise_name, customer_id, customer_email = res

                result.append(
                    ReservationSummarySchema(
                        cruise_id=cruise_id,
                        customer_email=customer_email,
                        num_place=cabin_places,
                        cruise_name=cruise_name,
                        customer_id=customer_id
                    )
                )

            return result

