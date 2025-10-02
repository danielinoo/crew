from uuid import UUID
from fastapi import HTTPException
from pydantic import ValidationError
from repository.place_repository import PlaceRepository
from schema.all_schemas import placeBase
from service.base_service import BaseService
from database.database_manager import db_manager

class PlaceService(BaseService):
    def __init__(self):
        self.place_repository = PlaceRepository()
        super().__init__(self.place_repository)

    def list_places(self, destination_id: UUID):
        with db_manager.get_session() as session:
            try:
                places = self.place_repository.get_by_destination_id(session, destination_id)
                if places is None: raise TypeError 
                return [placeBase.model_validate({
                    "place_id": place.id,
                    "place_name": place.name_place,
                    "is_enabled": place.is_enabled
                }, from_attributes=True) for place in places]
            except (ValidationError, TypeError) as e:
                raise HTTPException(status_code=422)