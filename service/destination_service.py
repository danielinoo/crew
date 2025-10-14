from repository.destination_repository import DestinationRepository
from schema.all_schemas import DestinationListPlaces, SearchDestinations, placeBase
from service.base_service import BaseService
from database.database_manager import db_manager

destination_repository = DestinationRepository()

class DestinationService(BaseService):

    def __init__(self): 
        self.destination_repository = destination_repository
        super().__init__(self.destination_repository)

    def search_destinations(self, filters: SearchDestinations):
        with db_manager.get_session() as session:
            if not filters.continent and not filters.type:
                return self.destination_repository.get_all(session)
            return self.destination_repository.search_destinations(session, continent = filters.continent , type = filters.type)
