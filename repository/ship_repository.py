from models.ship import Ship
from repository.base_repository import BaseRepository


class ShipRepository(BaseRepository[Ship]):
    def __init__(self, model: Ship):
        super().__init__(model)