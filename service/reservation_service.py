from typing import List

from sqlalchemy import UUID
from repository.cruise_repository import CruiseRepository
from repository.itinerary_repository import ItineraryRepository
from repository.ship_repository import ShipRepository
from schema.all_schemas import ReservationDetailsSchema, ReservationSummarySchema
from models.cab_res import CabRes
from models.cabins import Cabin
from models.reservation import Reservation
from repository.reservation_repository import ReservationRepository
from service.base_service import BaseService
from service.auth_service import AuthService
from database.database_manager import db_manager
from sqlalchemy.orm import joinedload

user_ser = AuthService()

class ReservationService(BaseService):
    def __init__(self):
        self.reservation_repository = ReservationRepository()
        self.cruise_repository = CruiseRepository()
        self.ship_repository = ShipRepository()
        self.itinerary_repository = ItineraryRepository()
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
          reservations = session.query(Reservation).options(
            joinedload(Reservation.customer),
            joinedload(Reservation.cruise),
            joinedload(Reservation.cabin_associations).joinedload(CabRes.cabin)
        ).all()
          
        result = []
        for res in reservations:
            customer = res.customer
            cruise_name = res.cruise.name_cruise or "N/D"

            user = user_ser.get_by_id(customer.id)
            if res.cabin_associations and res.cabin_associations[0].cabin:
                cabin_places = res.cabin_associations[0].cabin.num_places

            customer_email = user.email if user else "N/D"


            result.append(ReservationSummarySchema(
                reservation_id=res.id,
                customer_email=customer_email,
                num_place=cabin_places,
                cruise_name=cruise_name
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
            print(f"\n\n\n\n TOTAL PRICE: {total_price} \n\n\n")
        return ReservationDetailsSchema.model_validate({

            "id": str(reservation_data.id),
    
            "cruise": {
                "id": reservation_data.cruise.id,
                "name_cruise": reservation_data.cruise.name_cruise,
                "date_start": reservation_data.cruise.date_start,
                "date_end": reservation_data.cruise.date_end,
                "type_cruise": reservation_data.cruise.type_cruise,
            },

            "price": total_price,
            "status": status,
            
            "ship": {
                "id": reservation_data.cruise.ship.id,
                "name_ship": reservation_data.cruise.ship.name_ship,
                "gradoconf": reservation_data.cruise.ship.gradoconf,
            },

            "itinerary_name": reservation_data.cruise.itinerary.name_itinerary,
            
            "cabins": [
                {
                    "id": str(cabin.id),
                    "type_cabin": cabin.type_cabin
                }
                for cabin in reservation_data.cabins
            ]
           
        })
