#from schema.cruise_schema import CruiseSchema
from repository.cruise_repository import CruiseRepository
from repository.itinerary_repository import ItineraryRepository
from repository.ship_repository import ShipRepository
from service.base_service import BaseService
from database.database_manager import db_manager

class CruiseService(BaseService):

    def __init__(self): 
        self.cruise_repository = CruiseRepository()
        super().__init__(self.cruise_repository)

    def get_cruise_list(self):
        with db_manager.get_session() as session:
            return self.cruise_repository.get_all(session)
    
    def get_by_id(self, id):
        with db_manager.get_session() as session:
            return self.cruise_repository.get_by_id(session, id)
    
    def get_by_itinerary(self, id):
        with db_manager.get_session() as session:
            return self.cruise_repository.get_by_itinerary(session, id)