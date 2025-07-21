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
                raise NotFoundError("Destinazione non trovata")
            return self.itinerary_repository.add_destination(session, itinerary, destination)
            