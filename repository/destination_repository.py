from typing import List, Optional
from models.cruise import Cruise
from models.destination import Destination
from models.itinerary import Itinerary
from repository.base_repository import BaseRepository
from sqlalchemy.orm import Session, joinedload, selectinload
from sqlalchemy import select, exists

class DestinationRepository(BaseRepository[Destination]):

    def __init__(self):
        super().__init__(Destination)
    
    def search_destinations(self,session: Session,continent: Optional[str] = None,type_dest: Optional[str] = None, ) -> List[Destination]:
        at_leat_one_cruise = (select(Itinerary.id)
            .where(Itinerary.is_enabled == True)
            .where(exists().where(Cruise.itinerary_id == Itinerary.id))
            .subquery()
        )
        
        query = session.query(self.model).join(Destination.itineraries).filter(Itinerary.id.in_(select(at_leat_one_cruise))).options(joinedload(self.model.itineraries))
        if continent:
            query = query.filter(self.model.continent == continent)
        if type_dest:
            query = query.filter(self.model.type_destination == type_dest)

        
        return query.all()

    def get_map_data(self, session: Session) -> List[Destination]:
        at_leat_one_cruise = (select(Itinerary.id)
            .where(Itinerary.is_enabled == True)
            .where(exists().where(Cruise.itinerary_id == Itinerary.id))
            .subquery()
        )
        return (session.query(self.model)
            .join(Destination.itineraries)
            .filter(Itinerary.id.in_(select(at_leat_one_cruise)))
            .options(
                selectinload(self.model.itineraries)
                    .load_only(Itinerary.name_itinerary, Itinerary.id)
            ).distinct().all()
        )