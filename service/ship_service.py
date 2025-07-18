from repository.ship_repository import ShipRepository
from service.base_service import BaseService
from database.database_manager import db_manager

ship_repository = ShipRepository()

class ShipService(BaseService):

    def __init__(self): 
        self.ship_repository = ship_repository
        super().__init__(self.ship_repository)

