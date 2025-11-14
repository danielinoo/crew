from collections import Counter
from typing import Any, List
from uuid import UUID
from fastapi import HTTPException
from pydantic import ValidationError
from models.cruise import Cruise
from repository.ship_repository import ShipRepository
from schema.all_schemas import AllCruiseInfo, BaseCruiseSchema, CruiseCreationSchema, CruiseListData, CruiseSummary, CruiseUpdateSchema, DepArrInput, DepArrOutput, FilterInput, StatData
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
            try: 
                cruises_list = self.cruise_repository.get_all_cruises_data(session)
                if cruises_list is None: raise TypeError
                return [CruiseListData.model_validate({
                    'id': str(cruise.id), 
                    'name_cruise': cruise.name_cruise, 
                    'date_start': cruise.date_start, 
                    'date_end': cruise.date_end, 
                    'type_cruise': cruise.type_cruise, 
                    'img_url': cruise.img_url, 
                    'is_enabled': cruise.is_enabled, 
                    'itinerary_id': cruise.itinerary_id,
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
            except (ValidationError, TypeError, AttributeError) as e:
                raise HTTPException(status_code=422, detail=e)
            except Exception as e:
                raise HTTPException(status_code=500, detail=e) 

    def get_cruise_details(self, cruise_id: UUID):
        with db_manager.get_session() as session:
            try: 
                cruise_data = self.cruise_repository.get_cruise_details(session, cruise_id)
                if cruise_data is None: raise TypeError
                return AllCruiseInfo.model_validate({
                    "id": cruise_data.id,
                    "created_at": cruise_data.created_at,
                    "updated_at": cruise_data.updated_at,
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
                    "itinerary_id": cruise_data.itinerary.id,
                    "itinerary_name": cruise_data.itinerary.name_itinerary,
                    "destination_associations": [{
                        "id": deparr.id,
                        "arrive": deparr.arrive,
                        "departure": deparr.departure,
                        "destination": {
                            "id": deparr.destination.id,
                            "name_destination": deparr.destination.name_destination,
                            "continent": deparr.destination.continent,
                            "type_destination": deparr.destination.type_destination, 
                            "is_enabled" : None,
                            "img_url": deparr.destination.img_url if deparr.destination.img_url else None
                        },
                    } for deparr in cruise_data.destination_associations],
                })
            except (ValidationError, TypeError, AttributeError) as e:
                raise HTTPException(status_code=422, detail=e)
            except Exception as e:
                raise HTTPException(status_code=500, detail=e)

    def get_depArr(self, cruise_id):
        with db_manager.get_session() as session:
            try:
                dep_arr_list = self.cruise_repository.get_depArr(session, cruise_id)
                if not dep_arr_list: return []
                return [DepArrOutput.model_validate({
                    "id": dep.id,
                    "arrive": dep.arrive,
                    "departure": dep.departure,
                    "destination_id": dep.destination_id,
                    "name_destination": dep.destination.name_destination
                }) for dep in dep_arr_list]
            except ValidationError:
                raise HTTPException(status_code=422)
            except Exception as e:
                raise HTTPException(status_code=500, detail=e)

    def add_destinations(self, cruise_id: UUID, data: List[DepArrInput]):
        with db_manager.get_session() as session:
            try:
                cruise = self.cruise_repository.get_by_id(session, cruise_id)
                if cruise is None: raise NotFoundError
                if not isinstance(cruise, Cruise): raise TypeError
                self.cruise_repository.add_many(session, cruise_id, data)
                session.refresh(cruise)
                return cruise
            except NotFoundError:
                raise HTTPException(status_code=404)
            except TypeError:
                raise HTTPException(status_code=422)
            except Exception as e:
                session.rollback()
                raise HTTPException(status_code=500, detail=e)

    def delete_destinations(self, cruise_id: UUID, data: List[UUID]):
        with db_manager.get_session() as session:
            try:
                cruise = self.cruise_repository.get_by_id(session, cruise_id)
                if cruise is None: raise NotFoundError
                if not isinstance(cruise, Cruise): raise TypeError
                self.cruise_repository.delete_many(session, cruise_id, data)
                session.refresh(cruise)
                return cruise
            except NotFoundError:
                raise HTTPException(status_code=404)
            except TypeError:
                raise HTTPException(status_code=422)
            except Exception as e:
                session.rollback()
                raise HTTPException(status_code=500, detail=e)

    def get_cruise_summary(self):
        with db_manager.get_session() as session:
            try: 
                cruise_sum = self.cruise_repository.cruise_summary(session)
                return [CruiseSummary.model_validate({
                    "cruise_name": row.cruise_name,
                    "ship_name": row.ship_name,
                    "itinerary_name": row.itinerary_name,
                    "continent": row.continent
                }, from_attributes=True) for row in cruise_sum]
            except (ValidationError, TypeError, AttributeError) as e:
                raise HTTPException(status_code=422, detail=e)
            except Exception as e:
                raise HTTPException(status_code=500, detail=e)

    def add_img(self, cruise_id: UUID, file_name):
        if not isinstance(file_name, str): raise TypeError
        with db_manager.get_session() as session:
            try: 
                result = self.cruise_repository.add_img(session, cruise_id, file_name)
                if not isinstance(result, Cruise): raise TypeError
                return result
            except TypeError:
                raise HTTPException(status_code=422)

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
            try:
                if date_start:
                    date_start = parser.parse(date_start)
                if date_end:
                    date_end = parser.parse(date_end)
                filtered_cruises = self.cruise_repository.search_filtered_cruises(session, name_itinerary, date_start, date_end, cruise_type, gradoconf) 
                if filtered_cruises is None:
                    raise TypeError
                if len(filtered_cruises) < 1: 
                    return filtered_cruises
                cruise_cabins = [{"cruise_id": cruise.id, "cabins_options": self.tuple_to_map(self.partizioni_nonordinate(num_guests, num_cabins))} for cruise in filtered_cruises]
                response = [CruiseListData.model_validate({
                    'id': str(cruise.id), 
                    'name_cruise': cruise.name_cruise, 
                    'date_start': cruise.date_start, 
                    'date_end': cruise.date_end, 
                    'type_cruise': cruise.type_cruise, 
                    'img_url': cruise.img_url, 
                    'is_enabled': cruise.is_enabled, 
                    'itinerary_id': cruise.itinerary_id,
                    "name_itinerary": cruise.name_itinerary, 
                    'ship': {
                        'id' : cruise.ship_id, 
                        'name_ship': cruise.name_ship,
                        'gradoconf': cruise.gradoconf,
                        'is_enabled': cruise.ship_is_enabled
                    },
                    'lowest_price': (
                        next(
                            (self.ship_repository.get_cheapest_option(session, elem["cruise_id"], elem["cabins_options"])
                            for elem in cruise_cabins if elem["cruise_id"] == cruise.id),
                            None
                        ) if num_guests > 0 and num_cabins > 0
                        else self.ship_repository.get_lowest_available_price(session, cruise.ship_id)
                    ),
                    'highest_price': (
                        next(
                            (self.ship_repository.get_most_exp_option(session, elem["cruise_id"], elem["cabins_options"])
                            for elem in cruise_cabins if elem["cruise_id"] == cruise.id),
                            None
                        ) if num_guests > 0 and num_cabins > 0
                        else self.ship_repository.get_highest_available_price(session, cruise.ship_id)
                    )
                }, from_attributes=True) for cruise in filtered_cruises]
                return [elem for elem in response if elem.lowest_price is not None or elem.highest_price is not None]
            except (TypeError, ValidationError) as e:
                raise HTTPException(status_code=422, detail=e)
            except Exception as e: 
                raise HTTPException(status_code=500, detail=e)

    def filter_cruises(self, filters: FilterInput) -> List[BaseCruiseSchema]:
        with db_manager.get_session() as session:
            try: 
                ascending = True if filters.order != "desc" else False
                cruises = self.cruise_repository.filter_all(session=session, column_sort=filters.column_sort, ascending=ascending, columns_search=filters.column_search, text=filters.text)
                return [BaseCruiseSchema.model_validate({
                    "id": str(cruise.id),
                    "name_cruise": cruise.name_cruise,
                    "date_start": cruise.date_start,
                    "date_end": cruise.date_end,
                    "type_cruise": cruise.type_cruise,
                    "img_url": cruise.img_url,
                    "is_enabled": cruise.is_enabled 
                }, from_attributes=True) for cruise in cruises]
            except (TypeError, ValidationError) as e:
                raise HTTPException(status_code=422, detail=e)
            except Exception as e:
                raise HTTPException(status_code=500, detail=e)
            
    def cruise_update(self, id: UUID, schema: CruiseUpdateSchema) -> Any:
        with db_manager.get_session() as session:
            try: 
                cruise = self.cruise_repository.get_by_id(session, id)
                if cruise is None: raise TypeError
                if schema.itinerary_id and cruise.itinerary_id != schema.itinerary_id:
                    self.cruise_repository.del_depArr(session, id)
                return self.cruise_repository.update(session, id, **schema.model_dump())
            except TypeError:
                raise HTTPException(status_code=422)
            except Exception as e:
                raise HTTPException(status_code=500, detail=e)
            
    def get_stat(self):
        with db_manager.get_session() as session:
            try:
                stats = self.cruise_repository.get_stat(session)
                return StatData.model_validate({
                    "count_reservations": stats["count_reservations"],
                    "count_cruise": stats["count_cruise"],
                    "count_destination": stats["count_destination"]
                })
            except (TypeError, ValidationError) as e:
                raise HTTPException(status_code=422, detail=e)
            except Exception as e:
                raise HTTPException(status_code=500, detail=e)
            
    def create_cruise(self, schema: CruiseCreationSchema):
        with db_manager.get_session() as session:
            try:
                ship = self.ship_repository.get_by_id(session, schema.ship_id)
                if ship is None: raise TypeError
                cruise = self.cruise_repository.create(session=session, ship_id=schema.ship_id, itinerary_id=schema.itinerary_id, name_cruise=schema.name_cruise, 
                    date_start=schema.date_start, date_end=schema.date_end, type_cruise=schema.type_cruise, tot_cabins=len(ship.cabins))
                if cruise is None: raise TypeError
                return CruiseCreationSchema.model_validate({
                    "ship_id": cruise.ship_id,
                    "itinerary_id": cruise.itinerary_id,
                    "name_cruise": cruise.name_cruise,
                    "date_start": cruise.date_start,
                    "date_end":  cruise.date_end,
                    "type_cruise": cruise.type_cruise
                })
            except (TypeError, ValidationError) as e:
                raise HTTPException(status_code=422, detail=e)
            except Exception as e:
                raise HTTPException(status_code=500, detail=e)