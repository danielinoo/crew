from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import UUID
from models.cabins import Cabin
from repository.cabin_repository import CabinRepository
from schema.all_schemas import ListCabinShip, NewCabinSchema
from service.base_service import BaseService
from database.database_manager import db_manager

class CabinService(BaseService):
    def __init__(self):
        self.cabins_repository = CabinRepository()
        super().__init__(self.cabins_repository)

    def check_unique_constr(self, ship_id: UUID, num_cabin: str):
        with db_manager.get_session() as session:
            try: 
                result = self.cabins_repository.check_unique_constr(session, ship_id, num_cabin)
                if result and not isinstance(result, Cabin):
                    raise TypeError
                if result and isinstance(result, Cabin):
                    return True
                if result is None:
                    return False
            except TypeError as e:
                raise HTTPException(status_code=422)
            
    def get_list_cabin(self, ship):
        with db_manager.get_session() as session:
            try:
                cabins = self.cabins_repository.list_cabin(session, ship.id)
                if cabins is None: raise TypeError
                return ListCabinShip.model_validate({
                    "ship_id": ship.id,
                    "ship_name": ship.name_ship,
                    "cabins": [{
                        "id": cab.id,
                        "num": cab.num,
                        "ship_id": cab.ship_id,
                        "type_cabin": cab.type_cabin,
                        "num_places": cab.num_places,
                        "price": cab.price,
                        "is_enabled": cab.is_enabled
                    } for cab in cabins]
                })
            except (TypeError, ValidationError) as e:
                raise HTTPException(status_code=422)
        
    def add_cabin(self, schema: NewCabinSchema):
        with db_manager.get_session() as session:
            try:
                return self.cabins_repository.create(session, num=schema.num, ship_id=schema.ship_id, type_cabin=schema.type_cabin, num_places=schema.num_places, price=schema.price)
            except (TypeError, ValidationError) as e:
                raise HTTPException(status_code=422, detail=e)
            except Exception as e:
                raise HTTPException(status_code=500, detail=e)
    
    def deactivate(self, cabin_id: UUID, ship_id: UUID):
        with db_manager.get_session() as session:
            try:
                return self.cabins_repository.deactivate(session, cabin_id, ship_id)
            except (TypeError, ValidationError) as e:
                raise HTTPException(status_code=422, detail=e)
            except Exception as e:
                raise HTTPException(status_code=500, detail=e)