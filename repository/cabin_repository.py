from sqlalchemy.orm import Session
from models.cabins import Cabin
from repository.base_repository import BaseRepository

class CabinRepository(BaseRepository[Cabin]):
    def __init__(self):
        super().__init__(Cabin)