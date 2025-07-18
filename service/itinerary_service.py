from repository.itinerary_repository import ItineraryRepository
from service.base_service import BaseService


itinerary_repository = ItineraryRepository()

class ItineraryService(BaseService):

    def __init__(self): 
        self.itinerary_repository = itinerary_repository
        super().__init__(self.itinerary_repository)

