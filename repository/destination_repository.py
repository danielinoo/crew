from models.destination import Destination
from repository.base_repository import BaseRepository

class DestinationRepository(BaseRepository[Destination]):
    def __init__(self):
        super().__init__(Destination)
