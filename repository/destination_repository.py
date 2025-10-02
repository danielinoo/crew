from uuid import UUID
from models.destination import Destination
from models.place import Place
from repository.base_repository import BaseRepository
from sqlalchemy.orm import Session, selectinload

class DestinationRepository(BaseRepository[Destination]):
    def __init__(self):
        super().__init__(Destination)