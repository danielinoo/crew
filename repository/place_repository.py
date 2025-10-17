from sqlalchemy.orm import Session, joinedload
from models.place import Place
from repository.base_repository import BaseRepository

class PlaceRepository(BaseRepository[Place]):
    def __init__(self):
        super().__init__(Place)

    def get_by_destination_id(self, session: Session, destination_id):
        return session.query(self.model).filter(self.model.destination_id == destination_id).all()
