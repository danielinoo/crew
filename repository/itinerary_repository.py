from models.itinerary import Itinerary
from repository.base_repository import BaseRepository


class ItineraryRepository(BaseRepository[Itinerary]):
    def __init__(self):
        super().__init__(Itinerary)