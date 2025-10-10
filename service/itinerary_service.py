from typing import Optional
from schema.all_schemas import ItineraryReservations, SummaryItinerary
from repository.destination_repository import DestinationRepository
from repository.itinerary_repository import ItineraryRepository
from service.base_service import BaseService
from database.database_manager import db_manager
from utility.exceptions import NotFoundError

itinerary_repository = ItineraryRepository()

class ItineraryService(BaseService):

    def __init__(self): 
        self.itinerary_repository = itinerary_repository
        self.destination_repository = DestinationRepository()
        super().__init__(self.itinerary_repository)

    def add_destination(self, itinerary_id, destination_id):
        with db_manager.get_session() as session:
            itinerary = self.itinerary_repository.get_by_id(session, itinerary_id)
            destination = self.destination_repository.get_by_id(session, destination_id)
            if not destination.id:
                raise NotFoundError("Destination not found")
            return self.itinerary_repository.add_destination(session, itinerary, destination)
        
    def get_itinerary_reservation(self):
        with db_manager.get_session() as session:
            res_iti = self.itinerary_repository.get_itinerary_reservation(session)
            return [ItineraryReservations.model_validate({"itinerary_name": itinerary.itinerary_name, "count_reservations": itinerary.count_reservations}, from_attributes=True) for itinerary in res_iti]

    
    def get_summary(self, text: Optional[str] = None):
        with db_manager.get_session() as session:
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