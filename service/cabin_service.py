from repository.cabin_repository import CabinRepository
from service.base_service import BaseService


class CabinService(BaseService):
    def __init__(self):
        self.cabins_repository = CabinRepository()
        super().__init__(self.cabins_repository)