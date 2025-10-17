from typing import List, Optional
from models.destination import Destination
from repository.base_repository import BaseRepository
from sqlalchemy.orm import Session, joinedload

from schema.all_schemas import DestinationMapData, ItineraryMap

class DestinationRepository(BaseRepository[Destination]):

    def __init__(self):
        super().__init__(Destination)
    
    def search_destinations(self, session: Session, continent: Optional[str] = None, type: Optional[str] = None):        
        if not continent:
            return session.query(Destination).filter(Destination.type_destination == type).all()
        if not type:
            return session.query(Destination).filter(Destination.continent == continent).all()
        return session.query(Destination).filter(Destination.continent == continent, Destination.type_destination == type).all()
    

    # def search_destinations(self,session: Session,continent: Optional[str] = None,type_dest: Optional[str] = None, ) -> List[Destination]:
    #     query = session.query(Destination).options(joinedload(Destination.itineraries))
    #     if continent:
    #         query = query.filter(Destination.continent == continent)
    #     if type_dest:
    #         query = query.filter(Destination.type_destination == type_dest)
    #     results = query.all()

    #     return results

    def get_map_data(self, session: Session) -> List[Destination]:
        return session.query(Destination).all()

    
