from uuid import UUID
from fastapi import HTTPException
from pydantic import ValidationError
from models.place import Place
from repository.place_repository import PlaceRepository
from schema.all_schemas import PlaceBase, PlaceList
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
                return [PlaceList.model_validate({
                    "id": place.id,
                    "name_place": place.name_place,
                    "is_enabled": place.is_enabled,
                    "img_url": place.img_url,
                    "destination_id": place.destination_id
                }, from_attributes=True) for place in places]
            except (ValidationError, TypeError) as e:
                raise HTTPException(status_code=422, detail=e)
            
    def add_img(self, place_id: UUID, file_name):
        if not isinstance(file_name, str):
            raise TypeError
        with db_manager.get_session() as session:
            try: 
                result = self.place_repository.add_img(session, place_id, file_name)
                if not isinstance(result, Place):
                    raise HTTPException(status_code=422)
                return result
            except Exception as e:
                raise HTTPException(status_code=500, detail=e)
            
    def get_places(self):
        with db_manager.get_session() as session:
            try:
                places = self.place_repository.get_all(session)
                if places is None: raise TypeError 
                return [PlaceList.model_validate({
                    "id": place.id,
                    "name_place": place.name_place,
                    "is_enabled": place.is_enabled,
                    "img_url": place.img_url,
                    "destination_id": place.destination_id
                }, from_attributes=True) for place in places]
            except (ValidationError, TypeError) as e:
                raise HTTPException(status_code=422, detail=e)