from repository.destination_repository import DestinationRepository
from service.base_service import BaseService


destination_repository = DestinationRepository()

class DestinationService(BaseService):

    def __init__(self): 
        self.destination_repository = destination_repository
        super().__init__(self.destination_repository)