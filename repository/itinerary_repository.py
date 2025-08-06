from sqlalchemy import func
from sqlalchemy.orm import Session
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
        results = (
            session.query(
                Itinerary.name_itinerary.label("itinerary_name"),
                func.count(Reservation.id).label("count_reservations"),
            )
            .join(Cruise, Cruise.itinerary_id == Itinerary.id)
            .join(Reservation, Reservation.cruise_id == Cruise.id)
            .filter(
                Itinerary.is_enabled == True,
                Cruise.is_enabled == True,
                Reservation.is_enabled == True,
            )
            .group_by(Itinerary.id)
            .order_by(func.count(Reservation.id).desc())
            .all()
        )
        return results
