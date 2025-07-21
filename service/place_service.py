from repository.place_repository import PlaceRepository
from service.base_service import BaseService


class PlaceService(BaseService):
    def __init__(self):
        self.place_repository = PlaceRepository()
        super().__init__(self.place_repository)