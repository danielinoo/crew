from typing import Optional
from sqlalchemy import func
from sqlalchemy.orm import Session, selectinload, load_only, with_loader_criteria
from models.cruise import Cruise
from models.iti_des import ItiDes
from models.reservation import Reservation
from models.destination import Destination
from models.itinerary import Itinerary
from repository.base_repository import BaseRepository

class ItineraryRepository(BaseRepository[Itinerary]):
    def __init__(self):
        super().__init__(Itinerary)

    def get_list_itinerary(self, session: Session):
        return (session.query(Itinerary)
            .options(
                selectinload(Itinerary.destinations) 
            ).all()
        )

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
            ) .all()
        )
    
    def get_summary(self, session: Session, text: Optional[str] = None):
        query = (
            session.query(
                Itinerary.id,
                Itinerary.name_itinerary,
                Itinerary.is_enabled,
                func.count(func.distinct(Cruise.id)).label("count_cruise"),
                func.count(func.distinct(ItiDes.destination_id)).label("count_destination")
            )
            .outerjoin(Cruise, Cruise.itinerary_id == Itinerary.id)
            .outerjoin(ItiDes, ItiDes.itinerary_id == Itinerary.id)
            .filter(Itinerary.is_enabled == True)
        )
        # Filtro testo su name_itinerary
        if text is not None:
            query = query.filter(Itinerary.name_itinerary.ilike(f"%{text}%"))
        results = query.group_by(Itinerary.id).all()
        return results


