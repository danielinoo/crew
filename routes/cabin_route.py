from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends
from models.cabins import Cabin
from models.ship import Ship
from service.ship_service import ShipService
from utility.dependencies import is_user_authorized, session_user
from schema.all_schemas import ListCabinShip, NewCabinSchema, CabinAllInfo, UserSchema
from service.cabin_service import CabinService
from utility.exceptions import DuplicatedError, NotFoundError

router = APIRouter(prefix="/cabin", tags=["cabin"])

cabin_service = CabinService()
ship_service = ShipService()

not_found_message = "Cabin not found"
invalid_response_message = "Invalid response"

@router.get("/{cabin_id}", response_model=CabinAllInfo)
def get_cabin(cabin_id: UUID):
    cabin = cabin_service.get_by_id(cabin_id)
    if not cabin:
        raise NotFoundError(not_found_message)
    return cabin

@router.get("/ship/{ship_id}/cabins",response_model=ListCabinShip)
def get_list_cabin(ship_id: UUID):
    ship = ship_service.get_by_id(ship_id)
    if ship is None:
        raise NotFoundError("Ship not found")
    if not isinstance(ship, Ship):
        raise TypeError(invalid_response_message)
    return cabin_service.get_list_cabin(ship)
     
@router.post("/", response_model=CabinAllInfo)
def create_cabin(cabin_data: NewCabinSchema, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    if cabin_service.check_unique_constr(cabin_data.ship_id, cabin_data.num):
        raise DuplicatedError("Cabin already exists")
    return cabin_service.add_cabin(cabin_data)

@router.delete("/{cabin_id}", response_model=CabinAllInfo)
def delete_cabin(cabin_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    cabin = cabin_service.get_by_id(cabin_id)
    if cabin is None:
        raise NotFoundError(not_found_message)
    if not isinstance(cabin, Cabin):
        raise TypeError(invalid_response_message)
    return cabin_service.deactivate(cabin_id, cabin.ship_id)

@router.put("/{cabin_id}", response_model=CabinAllInfo)
def update_cabin(cabin_data: NewCabinSchema, cabin_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    cabin = cabin_service.get_by_id(cabin_id)
    if cabin is None:
        raise NotFoundError(not_found_message)
    if not isinstance(cabin, Cabin):
        raise TypeError(invalid_response_message)
    return cabin_service.put_update(cabin_id, cabin_data)