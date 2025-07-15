from sqlalchemy.orm import Session
from models.cruise import Cruise
from repository.base_repository import BaseRepository

class CruiseRepository(BaseRepository[Cruise]):
    def __init__(self, model: Cruise):
        super().__init__(model)

    def get_by_itinerary(self, session: Session, id):
        return session.query(self.model).filter(self.model.itinerary_id == id).first()