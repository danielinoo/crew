#from schema.cruise_schema import CruiseSchema
from service.base_service import BaseService


class CruiseService(BaseService):
#cruise_repo: CruiseRepository, ship_repo: ShipRepository, itinerary_repo: ItineraryRepository versione completa dei parametri
#che mi serviranno quando avrò le altre repo
    def __init__(self, repository): 

        super().__init__(repository)


    def get_cruise_list(self):


#return self._repository