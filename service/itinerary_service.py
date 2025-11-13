from typing import Optional
from uuid import UUID
from fastapi import HTTPException
from pydantic import ValidationError
from schema.all_schemas import AllItineraryInfo, BaseItinerarySchema, ItineraryLimitInfo, ReservationsChart, SummaryItinerary
from repository.destination_repository import DestinationRepository
from repository.itinerary_repository import ItineraryRepository
from service.base_service import BaseService
from database.database_manager import db_manager
from utility.exceptions import Conflict, NotFoundError

itinerary_repository = ItineraryRepository()

class ItineraryService(BaseService):

    def __init__(self): 
        self.itinerary_repository = itinerary_repository
        self.destination_repository = DestinationRepository()
        super().__init__(self.itinerary_repository)

    def get_all_itineraries(self):
        with db_manager.get_session() as session:
            try:
                itineraries = self.itinerary_repository.get_list_itinerary(session)
                
                # Assicuriamoci di leggere le destinazioni dentro la sessione
                result = []
                for itinerary in itineraries:
                    destinations = [
                        {"id": d.id, "name_destination": d.name_destination, "is_enabled": d.is_enabled}
                        for d in itinerary.destinations
                    ]
                    result.append({
                        "id": itinerary.id,
                        "name_itinerary": itinerary.name_itinerary,
                        "created_at": itinerary.created_at,
                        "updated_at": itinerary.updated_at,
                        "is_enabled": itinerary.is_enabled,
                        "destinations": destinations
                    })
                
                return [BaseItinerarySchema.model_validate(i) for i in result]

            except (TypeError, ValidationError) as e:
                raise HTTPException(status_code=422, detail=str(e))
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))
        

    def add_destination(self, itinerary_id, destination_id):
        with db_manager.get_session() as session:
            try:
                itinerary = self.itinerary_repository.get_by_id(session, itinerary_id)
                if itinerary is None: raise TypeError
                destination = self.destination_repository.get_by_id(session, destination_id)
                if destination is None: raise TypeError
                itinerary_updated = self.itinerary_repository.add_destination(session, itinerary, destination)
                if itinerary_updated is None: raise TypeError
                return AllItineraryInfo.model_validate({
                    "id": itinerary_updated.id,
                    "name_itinerary": itinerary_updated.name_itinerary,
                    "created_at": itinerary_updated.created_at,
                    "updated_at": itinerary_updated.updated_at,
                    "cruises": [{
                        "id": cruise.id,
                        "name_cruise": cruise.name_cruise,
                        "date_start": cruise.date_start,
                        "date_end": cruise.date_end,
                        "type_cruise": cruise.type_cruise,
                        "img_url": cruise.img_url,
                        "is_enabled": cruise.is_enabled
                    } for cruise in itinerary_updated.cruises],
                    "destinations": [{
                        "id": destination.id,
                        "name_destination": destination.name_destination,
                        "continent": destination.continent,
                        "type_destination": destination.type_destination,
                        "is_enabled": destination.is_enabled
                    } for destination in itinerary_updated.destinations]
                })
            except (TypeError, ValidationError) as e:
                raise HTTPException(status_code=422, detail=e)
            
    def get_continents_reservations(self):
        with db_manager.get_session() as session:
            try:
                continents = ["Europe", "North America", "South America", "Central America", "Asia", "Africa", "Oceania"]
                return [ReservationsChart.model_validate({
                    "continent": continent,
                    "itineraries": self.itinerary_repository.get_itinerary_reservations(session, continent)
                }, from_attributes=True) for continent in continents]
            except ValidationError as e:
                raise HTTPException(status_code=422, detail=e)
            except Exception as e:
                raise HTTPException(status_code=500, detail=e)
    
    def get_summary(self, text: Optional[str] = None):
        with db_manager.get_session() as session:
            try:
                results = self.itinerary_repository.get_summary(session,text = text)
                summary_list = [
                    SummaryItinerary(
                        id=row.id,
                        name_itinerary=row.name_itinerary,
                        is_enabled=row.is_enabled,
                        count_cruise=row.count_cruise,
                        count_destination=row.count_destination
                    )
                    for row in results
                    if row.count_cruise > 0 and row.count_destination > 0  #ci deve essere almeno 1 destinazione e una crociera
                ]
                return summary_list
            except Exception as e:
                raise HTTPException(status_code=500, detail=e)
            
    def remove_destination(self, itinerary_id: UUID, destination_id: UUID):
        with db_manager.get_session() as session:
            try: 
                itinerary = self.itinerary_repository.get_by_id(session, itinerary_id)
                if itinerary is None: raise TypeError
                destination = self.destination_repository.get_by_id(session, destination_id)
                if destination is None: raise TypeError
                if destination in itinerary.destinations:
                    itinerary_updated = self.itinerary_repository.remove_destination(session, itinerary_id, destination_id)
                    if itinerary_updated is False: raise Conflict
                    return itinerary_updated
                else: raise NotFoundError
            except (TypeError, ValidationError) as e:
                raise HTTPException(status_code=422, detail=e)
            except Conflict:
                raise HTTPException(status_code=409)
            except NotFoundError:
                raise HTTPException(status_code=404)
            except Exception as e:
                raise HTTPException(status_code=500, detail=e)
            
    def get_list_active(self):
        with db_manager.get_session() as session:
            try: 
                active_itineraries = self.itinerary_repository.get_all_active(session)
                if active_itineraries is None: raise TypeError
                return [ItineraryLimitInfo.model_validate({
                    "name_itinerary": itinerary.name_itinerary,
                    "id": itinerary.id
                }, from_attributes=True) for itinerary in active_itineraries]
            except (TypeError, ValidationError) as e:
                raise HTTPException(status_code=422, detail=e)
            except Exception as e:
                raise HTTPException(status_code=500, detail=e)