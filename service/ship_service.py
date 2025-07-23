from models.cabins import Cabin
from repository.ship_repository import ShipRepository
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

    def get_cabins(self, ship_id, type_cabins, cruise_id):
        with db_manager.get_session() as session:
            #controllo esistenza nave
            if not self.ship_repository.get_by_id(session, ship_id):
                raise NotFoundError("Ship not found")
            #controllo che type_cabins sia valido
            if type_cabins not in TipoCabin.__members__:
                raise ValidationError("Invalid value for type_cabin")
            #cerco tra le cabine associate alla nave quelle che:
            # -corrispondono per tipo
            # -non sono prenotate
            available_cabins = self.ship_repository.get_available_cabins(session, ship_id, type_cabins, cruise_id)
            #se non esistono errore
            if not available_cabins:
                raise NotFoundError(f"No cabins of type {type_cabins} available for this cruise")
            return available_cabins
