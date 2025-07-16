from repository.ship_repository import ShipRepository
from service.base_service import BaseService
from database.database_manager import db_manager

ship_repository = ShipRepository()

class ShipService(BaseService):

    def __init__(self): 
        self.ship_repository = ship_repository
        super().__init__(self.ship_repository)

    def get_ship_list(self):
        with db_manager.get_session() as session:
            return self.ship_repository.get_all(session)
    
    def get_by_id(self, id):
        with db_manager.get_session() as session:
            return self.ship_repository.get_all(session, id)