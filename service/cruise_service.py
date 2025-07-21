#from schema.cruise_schema import CruiseSchema
from repository.cruise_repository import CruiseRepository
#from repository.itinerary_repository import ItineraryRepository
#from repository.ship_repository import ShipRepository
from schema.cruise_schema import *
from service.base_service import BaseService
from database.database_manager import db_manager

cruise_repository = CruiseRepository()

class CruiseService(BaseService):

    def __init__(self): 
        self.cruise_repository = cruise_repository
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
        
    def create_cruise(self, cruise_schema: CruiseCreationSchema):
        with db_manager.get_session() as session:
            cruise_entity = cruise_schema.model_dump()
            return self.cruise_repository.create(session, **cruise_entity)
        
    def update_cruise(self, id, cruise_schema: CruiseUpdateSchema):
        with db_manager.get_session() as session:
            cruise_entity = cruise_schema.model_dump()
            return self.cruise_repository.update(session, id, **cruise_entity)
        
    def delete_cruise(self, id):
        with db_manager.get_session() as session:
            # return self.cruise_repository.update(session, id, {"deleted": True})
            return self.cruise_repository.update(session, id, deleted=True)

        