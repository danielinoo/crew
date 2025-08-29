from uuid import UUID
from repository.ship_repository import ShipRepository
from schema.all_schemas import CruiseListData, CruiseSummary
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
        self.ship_repository = ShipRepository()
        super().__init__(self.cruise_repository)
        
    def get_cruise_list(self):
        with db_manager.get_session() as session:
            cruises_list = self.cruise_repository.get_all_cruises_data(session)
            return [CruiseListData.model_validate({
                'id': str(cruise.id), 
                'name_cruise': cruise.name_cruise, 
                'date_start': cruise.date_start, 
                'date_end': cruise.date_end, 
                'type_cruise': cruise.type_cruise, 
                'img_url': cruise.img_url, 
                'is_enabled': cruise.is_enabled, 
                'name_itinerary': cruise.name_itinerary, 
                'ship': {
                    'id' : cruise.ship_id, 
                    'name_ship': cruise.name_ship,
                    'gradoconf': cruise.gradoconf,
                },
                'price': self.ship_repository.get_lowest_available_price(session, cruise.ship_id)
                }, from_attributes=True) for cruise in cruises_list]

    def get_by_id(self, cruise_id):
        with db_manager.get_session() as session:
            return self.cruise_repository.get_cruise_with_destination(session, cruise_id)

    def get_by_itinerary(self, itinerary_name):
        with db_manager.get_session() as session:
            return self.cruise_repository.get_by_itinerary(session, itinerary_name)

    def add_destination(self, cruise_id, arrive, departure, destination_id):
        with db_manager.get_session() as session:
            cruise = self.cruise_repository.get_by_id(session, cruise_id)
            destination = self.destination_repository.get_by_id(session, destination_id)
            if not destination:
                raise NotFoundError("Destination not found")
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

    def get_cruise_summary(self):
        with db_manager.get_session() as session:
            cruiseSum = self.cruise_repository.cruise_summary(session)
            results = []

            for row in cruiseSum:
                summary = CruiseSummary(
                    cruise_name=row.cruise_name,
                    itinerary_name=row.itinerary_name,
                    continent=row.continent,
                    ship_name=row.ship_name
                )
                results.append(summary)

            return results

    def add_img(self, cruise_id: UUID, file_name):
        with db_manager.get_session() as session:
            return self.cruise_repository.add_img(session, cruise_id, file_name)

    def search_filtered_cruises(self, selected_name_itinerary=None, selected_date_start=None, selected_date_end=None, selected_cruise_type=None, selected_gradoconf=None):
        with db_manager.get_session() as session:
            unfiltered_cruises = self.cruise_repository.get_all_cruises_data(session)
            filtered_cruises = []
            [filtered_cruises.append(self.cruise_repository.search_filtered_cruises(session, elem, selected_name_itinerary, selected_date_start, selected_date_end, selected_cruise_type, selected_gradoconf)) for elem in unfiltered_cruises]
            return filtered_cruises