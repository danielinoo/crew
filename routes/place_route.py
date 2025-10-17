from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends
from models.destination import Destination
from models.place import Place
from schema.all_schemas import DestinationDetails, PlaceCreationSchema, PlaceUpdateSchema, UserSchema, placeBase
from utility.dependencies import is_user_authorized
from service.place_service import PlaceService
from service.destination_service import DestinationService
from utility.exceptions import NotFoundError

router = APIRouter(prefix="/place", tags=["place"])

place_service = PlaceService()
des_service = DestinationService()


@router.get("", response_model=list[placeBase])
def get_place_list():
    return place_service.get_places()

@router.get("/place_destination/{place_id}", response_model=DestinationDetails)
def get_destination_from_place(place_id: UUID):
    place = place_service.get_by_id(place_id)
    if place is None:
        raise NotFoundError("Place not found")
    destination = des_service.get_by_id(place.destination_id)
    if destination is None: 
        raise NotFoundError("Destination not found")
    return destination

@router.put("/{place_id}", response_model=placeBase)
def update_place(place_id: UUID, place_data: PlaceUpdateSchema, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    place = place_service.get_by_id(place_id)
    if place is None:
        raise NotFoundError("Place not found")
    if not isinstance(place, Place):
        raise TypeError
    return place_service.put_update(place_id, place_data)

@router.delete("/{place_id}", response_model=placeBase)
def delete_place(place_id: UUID, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    place = place_service.get_by_id(place_id)
    if place is None:
        raise NotFoundError("Place not found")
    if not isinstance(place, Place):
        raise TypeError
    return place_service.deactivate(place_id)

@router.post("/", response_model=placeBase)
def create_place(place_data: PlaceCreationSchema, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    destination = des_service.get_by_id(place_data.destination_id)
    if destination is None:
        raise NotFoundError("Destination not found")
    if not isinstance(destination, Destination):
        raise TypeError
    return place_service.add(place_data)