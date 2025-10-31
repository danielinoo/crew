from typing import Optional
from fastapi import HTTPException
from sqlalchemy import delete, exists, func
from sqlalchemy.orm import Session, selectinload, load_only, with_loader_criteria
from models.cruise import Cruise
from models.iti_des import ItiDes
from models.reservation import Reservation
from models.destination import Destination
from models.itinerary import Itinerary
from repository.base_repository import BaseRepository
from schema.all_schemas import ItineraryReservations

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
    
    def get_itinerary_reservations(self, session: Session, continent: str):
        itineraries = (session.query(Itinerary)
            .options(
                selectinload(Itinerary.cruises)
                    .selectinload(Cruise.reservations)
                        .load_only(Reservation.id),
                load_only(Itinerary.name_itinerary),
                with_loader_criteria(Reservation, Reservation.is_enabled == True),
            ).filter(
                Itinerary.is_enabled == True,
            ).filter(
                Itinerary.destinations.any(Destination.continent == continent)
            ).all()
        )
        iti_res = [ItineraryReservations.model_validate({
            "itinerary_name": itinerary.name_itinerary,
            "count_reservations": sum(len(cruise.reservations) for cruise in itinerary.cruises)
        }) for itinerary in itineraries]
        return iti_res
    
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

    def remove_destination(self, session: Session, itinerary_id, destination_id):
        try:
            session.execute(
                delete(ItiDes).where(
                    ItiDes.itinerary_id == itinerary_id,
                    ItiDes.destination_id == destination_id
                )
            )
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            raise HTTPException(status_code=500, detail=f"COMMIT EXCEPTION, {e}")
    
    def get_all_active(self, session: Session):
        return session.query(self.model).where(self.model.is_enabled == True).where(exists().where(Cruise.itinerary_id == self.model.id)).all()