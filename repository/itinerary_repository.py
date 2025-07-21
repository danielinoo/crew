from sqlalchemy.orm import Session
from models.destination import Destination
from models.itinerary import Itinerary
from repository.base_repository import BaseRepository


class ItineraryRepository(BaseRepository[Itinerary]):
    def __init__(self):
        super().__init__(Itinerary)

    def add_destination(self, session: Session, itinerary: Itinerary, destination: Destination):
        itinerary.destinations.append(destination)
        session.commit()
        session.refresh(itinerary)
        return itinerary