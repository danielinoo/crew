from sqlalchemy.orm import Session
from models.place import Place
from repository.base_repository import BaseRepository

class PlaceRepository(BaseRepository[Place]):
    def __init__(self):
        super().__init__(Place)