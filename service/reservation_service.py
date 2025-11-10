from typing import List
from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import UUID
from repository.user_repository import UserRepository
from schema.all_schemas import BaseReservationSchema, CabinReservations, CabinReservationsStats, FilterInput, ReservationDetailsSchema, ReservationMarketingList, ReservationMarketingResponse, ReservationStats, ReservationSummarySchema
from models.reservation import Reservation
from repository.reservation_repository import ReservationRepository
from service.base_service import BaseService
from database.database_manager import db_manager
from utility.exceptions import Conflict

reservation_repo = ReservationRepository()

class ReservationService(BaseService):
    def __init__(self):
        self.reservation_repository = reservation_repo
        self.user_repository = UserRepository()
        super().__init__(self.reservation_repository)
    
    def make_reservation(self, customer_id: UUID, data: BaseReservationSchema):
        with db_manager.get_session() as session:
            try:
                for cab_id in data.cabins:
                    if not self.reservation_repository.check_availability(session, cab_id, data.cruise_id): raise Conflict
                reservation = self.reservation_repository.create(session, customer_id=customer_id, num_places=data.num_places, cruise_id=data.cruise_id)
                if not reservation:
                    raise TypeError
                [self.reservation_repository.create_cab_res(session, reservation.id, cab_id) for cab_id in data.cabins]
                return reservation.id
            except Conflict as e:
                raise HTTPException(status_code=409, detail=e)
            except TypeError as e:
                raise HTTPException(status_code=422, detail=e)
            except Exception as e:
                raise HTTPException(status_code=500, detail=e)
            
    def get_reservation_summary(self):
        with db_manager.get_session() as session:
            try: 
                reservations: List[Reservation] = reservation_repo.get_reservation_summary(session)
                return [ReservationSummarySchema.model_validate({
                    "cruise_id": res.cruise.id,
                    "customer_email": self.user_repository.get_email(session, res.customer_id),
                    "num_places": sum(cabin.num_places for cabin in res.cabins),
                    "cruise_name": res.cruise.name_cruise,
                    "customer_id": res.customer_id
                }, from_attributes=True) for res in reservations]
            except (TypeError, ValidationError) as e:
                raise HTTPException(status_code=422)

    def cancel_reservation(self, reservation_id: UUID):
        with db_manager.get_session() as session:
            try:
                return self.reservation_repository.cancel_reservation(session, reservation_id)      
            except Exception as e:
                raise HTTPException(status_code=500, detail=e)
            
    def get_reservation_details(self, reservation_id: UUID):
        with db_manager.get_session() as session:
            try: 
                reservation_data = self.reservation_repository.get_reservation_details(session, reservation_id)
                if reservation_data is None: raise TypeError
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
                    "price": self.reservation_repository.get_total_price(session, reservation_id),
                    "status": "Cancelled" if reservation_data.cancelled else "Active",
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
                        } for cabin in reservation_data.cabins] 
                })
            except (TypeError, ValidationError) as e:
                raise HTTPException(status_code=422)

    def filter_summary(self, filters: FilterInput) -> List[ReservationSummarySchema]:
        with db_manager.get_session() as session:
            try: 
                reservations = self.reservation_repository.filter_summary(session=session,column_search= filters.column_search,text= filters.text, column_sort = filters.column_sort, order = filters.order)
                if reservations is None: raise TypeError
                return [ReservationSummarySchema.model_validate({
                    "cruise_id": res.cruise.id,
                    "customer_email": self.user_repository.get_email(session, res.customer_id),
                    "num_places": sum(cabin.num_places for cabin in res.cabins),
                    "cruise_name": res.cruise.name_cruise,
                    "customer_id": res.customer_id
                }, from_attributes=True) for res in reservations]
            except (TypeError, ValidationError) as e:
                raise HTTPException(status_code=422, detail=e)
            
    def get_list_marketing(self, skip: int, limit: int):
        with db_manager.get_session() as session:
            try: 
                data = self.reservation_repository.get_list_marketing(session=session, skip=skip, limit=limit)
                if data is None or "results" not in data:
                    raise TypeError("Invalid response from repository")

                reservations = data["results"]
                total = data["total"]

                results = [
                    ReservationMarketingList.model_validate({
                        "customer_email": res.customer_email,
                        "reservation_id": res.reservation_id,
                        "name_cruise": res.name_cruise,
                        "cabins": list(res.cabins or []),
                        "cancelled": bool(res.cancelled) if res.cancelled is not None else False,
                        "price": self.reservation_repository.get_total_price(session, res.reservation_id),
                    }, from_attributes=True)
                    for res in reservations
                ]

                return ReservationMarketingResponse(total=total, results=results)

            except (TypeError, ValidationError) as e:
                raise HTTPException(status_code=422, detail=str(e))
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))

    def filter_marketing(self, cruise_id: UUID, skip: int = 0, limit: int = 9):        
        with db_manager.get_session() as session:
            try: 
                data = self.reservation_repository.filter_list_marketing(session=session,cruise_id=cruise_id, skip=skip, limit=limit)
                if data is None or "results" not in data:
                    raise TypeError("Invalid response from repository")

                reservations = data["results"]
                total = data["total"]

                results = [
                    ReservationMarketingList.model_validate({
                        "customer_email": res.customer_email,
                        "reservation_id": res.reservation_id,
                        "name_cruise": res.name_cruise,
                        "cabins": list(res.cabins or []),
                        "cancelled": bool(res.cancelled) if res.cancelled is not None else False,
                        "price": self.reservation_repository.get_total_price(session, res.reservation_id),
                    }, from_attributes=True)
                    for res in reservations
                ]

                return ReservationMarketingResponse(total=total, results=results)

            except (TypeError, ValidationError) as e:
                raise HTTPException(status_code=422, detail=str(e))
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))


    def get_reservation_stats(self):
        with db_manager.get_session() as session:
            try:
                result_stats = self.reservation_repository.get_reservation_stats_query(session=session)
                if result_stats is None:
                    raise TypeError

                cruises_data = []
                for itinerary in result_stats:
                    for cruise in itinerary.cruises:
                        if cruise.itinerary_id == itinerary.id:
                            itinerary_name = itinerary.name_itinerary
                            
                        else:
                            itinerary_name = None

                        cruises_data.append({
                            "cruise_id": str(cruise.id),
                            "name_cruise": cruise.name_cruise,
                            "itinerary_name": itinerary_name,
                            "date": cruise.date_start,
                            "count_reservations": len(cruise.reservations),
                        })

                itineraries_data = [
                    {
                        "itinerary_id": str(itinerary.id),
                        "itinerary_name": itinerary.name_itinerary,
                        "count_reservations": sum(len(cruise.reservations) for cruise in itinerary.cruises),
                    }
                    for itinerary in result_stats
                ]

                return ReservationStats.model_validate(
                    {
                        "cruises": cruises_data,
                        "itineraries": itineraries_data,
                        "tot_res_div": self.reservation_repository.get_destination_type_reservations(session, "Divertente"),
                        "tot_res_rom": self.reservation_repository.get_destination_type_reservations(session, "Romantica"),
                    },
                    from_attributes=True,
                )

            except (TypeError, ValidationError) as e:
                raise HTTPException(status_code=422, detail=str(e))
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))

    def get_cabin_res_stats(self, cruise_id: UUID):
        with db_manager.get_session() as session:
            try:
                stats = self.reservation_repository.get_cabin_res_stats(session, cruise_id=cruise_id)
                if stats is None: raise TypeError
                cruise, booked = stats
                
                return CabinReservationsStats.model_validate({
                    "name_cruise": cruise.name_cruise,
                    "cruise_id": cruise.id,
                    "tot_cabins": cruise.tot_cabins,
                    "booked_cabins": booked,
                    "available_cabins": cruise.tot_cabins - booked
                    
                })
            except (TypeError, ValidationError) as e:
                raise HTTPException(status_code=422, detail=e)
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))
            
 
    def get_cabin_reservations(self, cruise_id: UUID):
        with db_manager.get_session() as session:
            try:
                stats = self.reservation_repository.get_cabin_res_stats(session, cruise_id=cruise_id)
                if stats is None:
                    raise TypeError("Nessuna prenotazione trovata per questo cruise_id")

                cruise_obj, booked_total= stats

                results = self.reservation_repository.get_cabin_reservations(session, cruise_id)
                cabins_res = results["ship"]
                totals = results["totals"]

                if cabins_res is None:
                    raise TypeError("Nessuna cabina trovata per questo cruise_id")

                tot_sing = totals.tot_sing or 0
                tot_dop = totals.tot_dop or 0
                tot_fam = totals.tot_fam or 0
                return CabinReservations.model_validate({
                    "name_cruise": cruise_obj.name_cruise,
                    "cruise_id": cruise_obj.id,
                    "tot_cabins": cruise_obj.tot_cabins,
                    "booked_cabins": booked_total,
                    "available_cabins": cruise_obj.tot_cabins - booked_total,
                    "tot_sing": tot_sing,
                    "tot_dop": tot_dop,
                    "tot_fam": tot_fam,
                    "ship": {
                        "id": cabins_res.id,
                        "name_ship": cabins_res.name_ship
                    },
                    "cabins": [
                        {
                            "id": cabin.id,
                            "num": cabin.num,
                            "available": not self.reservation_repository.check_availability(session, cabin.id, cruise_id),
                            "type_cabin": cabin.type_cabin
                        } for cabin in cabins_res.cabins
                    ]
                })

            except (TypeError, ValidationError) as e:
                raise HTTPException(status_code=422, detail=str(e))
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))