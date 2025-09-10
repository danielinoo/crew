from collections import Counter
from typing import List
from uuid import UUID
from repository.ship_repository import ShipRepository
from schema.all_schemas import AllCruiseInfo, CruiseListData, CruiseSummary, FilterInput
from models.dep_arr import DepArr
from repository.cruise_repository import CruiseRepository
from repository.destination_repository import DestinationRepository
from service.base_service import BaseService
from database.database_manager import db_manager
from utility.exceptions import NotFoundError
from dateutil import parser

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
                    'is_enabled': cruise.ship_is_enabled,
                },
                'lowest_price': self.ship_repository.get_lowest_available_price(session, cruise.ship_id),
                'highest_price': None,
                }, from_attributes=True) for cruise in cruises_list]



    def get_cruise_details(self, cruise_id):
        with db_manager.get_session() as session:
            # 1) cruise, ship, itinerary, destination_associations query1
            cruise_data = self.cruise_repository.get_cruise_details(session, cruise_id)
            # 2) available_cabins query2 in base a cruise_data.ship_id
           # available_cabins = self.ship_repository.get_available_cabins(session, cruise_data.ship.id, cruise_id)
            return AllCruiseInfo.model_validate({
                "id": cruise_data.id,
                "name_cruise": cruise_data.name_cruise,
                "date_start": cruise_data.date_start,
                "date_end": cruise_data.date_end,
                "type_cruise": cruise_data.type_cruise,
                "img_url": cruise_data.img_url,
                "is_enabled": cruise_data.is_enabled,
                "ship": {
                    "id": cruise_data.ship.id,
                    "name_ship": cruise_data.ship.name_ship,
                    "is_enabled": cruise_data.ship.is_enabled,
                    "gradoconf": cruise_data.ship.gradoconf,
                },
                "itinerary_name": cruise_data.itinerary.name_itinerary,
                "itinerary_id" : cruise_data.itinerary.id,
                "destination_associations": [{
                    "id": deparr.id,
                    "arrive": deparr.arrive,
                    "departure": deparr.departure,
                    "destination": {
                        "id": deparr.destination.id,
                        "name_destination": deparr.destination.name_destination,
                        "continent": deparr.destination.continent,
                        "type_destination": deparr.destination.type_destination, 
                        "is_enabled" : None
                    },
                } for deparr in cruise_data.destination_associations],
                # "available_cabins": [{
                #     "id": cabin.id,
                #     "num": cabin.num,
                #     "ship_id": cabin.ship_id,
                #     "type_cabin": cabin.type_cabin,
                #     "num_places": cabin.num_places,
                #     "price": cabin.price,
                # } for cabin in available_cabins]
            })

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

    def partizioni_nonordinate(self, guests: int, cabins: int):
        result = []

        def rec(pos, residuo, max_val, corrente):
            if pos == cabins:
                if residuo == 0:
                    result.append(corrente.copy())
                return
            up_to = min(max_val, residuo)
            for x in range(up_to, -1, -1): 
                corrente.append(x)
                rec(pos + 1, residuo - x, x, corrente)
                corrente.pop()

        rec(0, guests, guests, [])
        return result

    def tuple_to_map(self, results):
        return [dict(Counter(res)) for res in results]
    

    def search_filtered_cruises(self, num_guests, num_cabins, name_itinerary=None, date_start=None, date_end=None, cruise_type=None, gradoconf=None):
        with db_manager.get_session() as session:
            formatted_date_start = parser.parse(date_start)
            formatted_date_end = parser.parse(date_end)
            filtered_cruises = self.cruise_repository.search_filtered_cruises(session, name_itinerary, formatted_date_start, formatted_date_end, cruise_type, gradoconf) 
            cruise_cabins = [{"cruise_id": cruise.id, "cabins_options": self.tuple_to_map(self.partizioni_nonordinate(num_guests, num_cabins))} for cruise in filtered_cruises]
            print(f"FILTERED CRUISES: {filtered_cruises}")
            if filtered_cruises:    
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
                    'lowest_price': [self.ship_repository.get_cheapest_option(session, elem["cruise_id"], elem["cabins_options"]) for elem in cruise_cabins if elem["cruise_id"] == cruise.id][0],
                    'highest_price': [self.ship_repository.get_most_exp_option(session, elem["cruise_id"], elem["cabins_options"]) for elem in cruise_cabins if elem["cruise_id"] == cruise.id][0]
                    }, from_attributes=True) for cruise in filtered_cruises]
            else:
                raise NotFoundError("No cruises found")

    def filter_cruises(self, filters: FilterInput) -> List[CruiseListData]:
        with db_manager.get_session() as session:
            ascending = True if filters.order != "desc" else False

            cruises = self.cruise_repository.filter_all( session=session, column_sort=filters.column_sort, ascending=ascending, columns_search=filters.column_search, text=filters.text)

            if not cruises:
                raise NotFoundError("No cruises found with given filters")
           
            result = [
                CruiseListData.model_validate(
                    {
                        "id": str(cruise.id),
                        "name_cruise": cruise.name_cruise,
                        "date_start": cruise.date_start,
                        "date_end": cruise.date_end,
                        "type_cruise": cruise.type_cruise,
                        "img_url": cruise.img_url,
                        "is_enabled": cruise.is_enabled,
                        "name_itinerary": cruise.itinerary.name_itinerary if cruise.itinerary else None,
                        "ship": {
                            "id": cruise.ship.id if cruise.ship else None,
                            "name_ship": cruise.ship.name_ship if cruise.ship else None,
                            "gradoconf": cruise.ship.gradoconf if cruise.ship else None,
                            "is_enabled": cruise.ship.is_enabled if cruise.ship else None,
                        },
                        "lowest_price": self.ship_repository.get_lowest_available_price(
                            session, cruise.ship.id
                        ) if cruise.ship else None,
                        "highest_price": None,
                    },
                    from_attributes=True,
                )
                for cruise in cruises
            ]


            return result
