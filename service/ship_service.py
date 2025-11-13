from fastapi import HTTPException
from repository.ship_repository import ShipRepository
from schema.all_schemas import CabinDB, CabinsListData
from service.base_service import BaseService
from database.database_manager import db_manager
from utility.exceptions import ValidationError

ship_repository = ShipRepository()

class ShipService(BaseService):

    def __init__(self): 
        self.ship_repository = ship_repository
        super().__init__(self.ship_repository)

    def get_cabins(self, ship_id, cruise_id):
        with db_manager.get_session() as session:
            try:
                if self.ship_repository.get_by_id(session, ship_id) is None: raise TypeError
                available_cabins = self.ship_repository.get_available_cabins(session, ship_id, cruise_id)
                if available_cabins is None: raise TypeError
                return CabinsListData.model_validate({
                    "lowest_price": self.ship_repository.get_lowest_available_price(session, ship_id),
                    "highest_price": self.ship_repository.get_highest_available_price(session, ship_id),
                    "cabins": [{
                        "id": str(cabin.id),
                        "num": cabin.num,
                        "ship_id": cabin.ship_id,
                        "type_cabin": cabin.type_cabin,
                        "num_places": cabin.num_places,
                        "price": round(cabin.price, 2) 
                    } for cabin in available_cabins]
                })
            except (TypeError, ValidationError) as e:
                raise HTTPException(status_code=422, detail=e)

    def get_filtered_cabins(self, ship_id, cruise_id, singola, doppia, famigliare, min_price=None, max_price=None):
        with db_manager.get_session() as session:
            try:
                if self.ship_repository.get_by_id(session, ship_id) is None: raise TypeError
                selected_types = {"singola": singola, "doppia": doppia, "famigliare": famigliare}
                available_cabins = self.ship_repository.get_filtered_cabins(session, ship_id, cruise_id, min_price, max_price, selected_types)
                if available_cabins is None: raise TypeError
                return [CabinDB.model_validate({
                    "id": str(cabin.id),
                    "num": cabin.num,
                    "ship_id": cabin.ship_id,
                    "type_cabin": cabin.type_cabin,
                    "num_places": cabin.num_places,
                    "price": round(cabin.price, 2)
                }, from_attributes=True )for cabin in available_cabins]
            except (TypeError, ValidationError) as e:
                raise HTTPException(status_code=422, detail=e)