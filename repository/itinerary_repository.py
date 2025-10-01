from sqlalchemy import func
from sqlalchemy.orm import Session, selectinload, load_only, with_loader_criteria
from models.cruise import Cruise
from models.reservation import Reservation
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
    
    def get_itinerary_reservation(self, session: Session):
        return (session.query(Itinerary)
            .options(
                selectinload(Itinerary.cruises)
                    .selectinload(Cruise.reservations)
                        .load_only(Reservation.id),
                load_only(Itinerary.name_itinerary),
                with_loader_criteria(Cruise, Cruise.is_enabled == True),
                with_loader_criteria(Reservation, Reservation.is_enabled == True)
            ).filter(
                Itinerary.is_enabled == True,
            ).all())
