from models.dep_arr import DepArr
from repository.cruise_repository import CruiseRepository
from repository.destination_repository import DestinationRepository
from service.base_service import BaseService
from database.database_manager import db_manager
from utility.exceptions import NotFoundError

cruise_repository = CruiseRepository()

class CruiseService(BaseService):

    def __init__(self): 
        self.cruise_repository = cruise_repository
        self.destination_repository = DestinationRepository()
        super().__init__(self.cruise_repository)
        
    def get_by_itinerary(self, id):
        with db_manager.get_session() as session:
            return self.cruise_repository.get_by_itinerary(session, id)

    def add_destination(self, cruise_id, arrive, departure, destination_id):
        with db_manager.get_session() as session:
            cruise = self.cruise_repository.get_by_id(session, cruise_id)
            destination = self.destination_repository.get_by_id(session, destination_id)
            if not destination.id:
                raise NotFoundError("Destinazione non trovata")
            association = DepArr(
                cruise_id=cruise_id,
                destination_id=destination_id,
                arrive=arrive,
                departure=departure
            )
            session.add(association)
            session.commit() 
            session.refresh(cruise)
            return cruise
            #Serialize to Pydantic *before* session closes
            #return CruiseResponse.from_orm(cruise)