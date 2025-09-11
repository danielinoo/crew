from repository.ship_repository import ShipRepository
from schema.all_schemas import CabinDB, CabinsListData
from service.base_service import BaseService
from database.database_manager import db_manager
from utility.exceptions import NotFoundError, ValidationError

ship_repository = ShipRepository()

from enum import Enum

class TipoCabin(str, Enum):
    singola = 'singola'
    doppia = 'doppia'
    famigliare = 'famigliare'

class ShipService(BaseService):

    def __init__(self): 
        self.ship_repository = ship_repository
        super().__init__(self.ship_repository)

    def get_cabins(self, ship_id, cruise_id, type_cabins=None):
        with db_manager.get_session() as session:
            if not self.ship_repository.get_by_id(session, ship_id):
                raise NotFoundError("Ship not found")
            if type_cabins != None and type_cabins not in TipoCabin.__members__:
                raise ValidationError("Invalid value for type_cabin")
            available_cabins = self.ship_repository.get_available_cabins(session, ship_id, cruise_id, type_cabins)
            if not available_cabins:
                raise NotFoundError(f"No cabins available for this cruise")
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

    def get_filtered_cabins(self, ship_id, cruise_id, singola, doppia, famigliare, min_price=None, max_price=None):
        with db_manager.get_session() as session:
            if not self.ship_repository.get_by_id(session, ship_id):
                raise NotFoundError("Ship not found")
            selected_types = {"singola": singola, "doppia": doppia, "famigliare": famigliare}
            available_cabins = self.ship_repository.get_filtered_cabins(session, ship_id, cruise_id, min_price, max_price, selected_types)
            if not available_cabins:
                raise NotFoundError(f"No cabins available for this cruise")
            return [CabinDB.model_validate({
                    "id": str(cabin.id),
                    "num": cabin.num,
                    "ship_id": cabin.ship_id,
                    "type_cabin": cabin.type_cabin,
                    "num_places": cabin.num_places,
                    "price": round(cabin.price, 2)
                }, from_attributes=True )for cabin in available_cabins]
            
