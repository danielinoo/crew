from sqlalchemy import UUID
from repository.cabin_repository import CabinRepository
from service.base_service import BaseService
from database.database_manager import db_manager


class CabinService(BaseService):
    def __init__(self):
        self.cabins_repository = CabinRepository()
        super().__init__(self.cabins_repository)

    def check_unique_constr(self, ship_id: UUID, num_cabin: str):
        with db_manager.get_session() as session:
            if self.cabins_repository.check_unique_constr(session, ship_id, num_cabin):
                return True
            return False
        
    def get_list_cabin(self, ship):
        with db_manager.get_session() as session:
            cabins = self.cabins_repository.list_cabin(session, ship.id)
            return {
                "ship_id": ship.id,
                "ship_name": ship.name_ship,
                "cabins": cabins
            }