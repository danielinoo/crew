from typing import Optional
from models.destination import Destination
from repository.base_repository import BaseRepository
from sqlalchemy.orm import Session

class DestinationRepository(BaseRepository[Destination]):
    def __init__(self):
        super().__init__(Destination)
    
    def search_destinations(self, session: Session, continent: Optional[str] = None, type: Optional[str] = None):
        

        
        if not continent:
            return session.query(Destination).filter(Destination.type_destination == type).all()
        
        if not type:
            return session.query(Destination).filter(Destination.continent == continent).all()
        
        return session.query(Destination).filter(Destination.continent == continent, Destination.type_destination == type).all()
    




    
