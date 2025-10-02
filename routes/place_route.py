from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException 
from models.place import Place
from schema.all_schemas import PlaceDB, PlaceInputSchema, UserSchema, placeBase
from utility.dependencies import is_user_authorized
from service.place_service import PlaceService
from service.destination_service import DestinationService
from utility.exceptions import NotFoundError

router = APIRouter(prefix="/place", tags=["place"])

place_service = PlaceService()
des_service = DestinationService()

#not used
@router.get("/")
def list_place():
    return place_service.get_list()

#not used
@router.get("/{place_id}",response_model=PlaceDB)
def get_place(place_id: UUID):
    place = place_service.get_by_id(place_id)
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")
    return place

@router.put("/{place_id}", response_model=placeBase)
def update_place(place_id: UUID, place_data: PlaceInputSchema, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    place = place_service.get_by_id(place_id)
    if place is None:
        raise NotFoundError("Place not found")
    if not isinstance(place, Place):
        raise TypeError
    return place_service.put_update(place_id, place_data)

@router.delete("/{place_id}", response_model=placeBase)
def delete_place(place_id: UUID, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    deleted_place = place_service.deactivate(place_id)
    if not deleted_place:
        raise HTTPException(status_code=404, detail="Place not found")
    return deleted_place

@router.post("/", response_model=placeBase)
def create_place(place_data: PlaceInputSchema, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    destination = des_service.get_by_id(place_data.destination_id)
    if destination is None:
        raise ValueError("Destination not found")
    return place_service.add(place_data)