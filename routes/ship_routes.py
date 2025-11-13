from typing import Annotated, List
from uuid import UUID
from fastapi import APIRouter, Depends
from models.ship import Ship
from schema.all_schemas import AllShipInfo, BaseShipSchema, FilterInput, ShipCreationSchema, ShipLimitInfo, ShipUpdateSchema, UserSchema
from service.ship_service import ShipService
from utility.dependencies import is_user_authorized, session_user
from utility.exceptions import NotFoundError

router = APIRouter(
    prefix="/ship",
    tags=["ship"]
)

ship_service = ShipService()

not_found_message = "Ship not found"
invalid_response_message = "Invalid response"

@router.get("", response_model=List[BaseShipSchema])
def get_ship_list():
    return ship_service.get_list()

@router.get("/limitInfo", response_model=List[ShipLimitInfo])
def get_ship_limit_info():
    return ship_service.get_list()

@router.get("/{ship_id}", response_model=AllShipInfo)
def get_ship(ship_id: UUID):
    ship = ship_service.get_by_id(ship_id)
    if ship is None:
        raise NotFoundError(not_found_message)
    return ship

@router.post("", response_model=ShipCreationSchema)
def create_ship(ship: ShipCreationSchema, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    return ship_service.add(ship)

@router.put("/{ship_id}", response_model=AllShipInfo)
def update_ship(ship_data: ShipUpdateSchema, ship_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    ship = ship_service.get_by_id(ship_id)
    if ship is None:
        raise NotFoundError(not_found_message)
    if not isinstance(ship, Ship):
        raise TypeError(invalid_response_message)
    return ship_service.put_update(ship_id, ship_data)

@router.delete("/{ship_id}", response_model=AllShipInfo)
def delete_ship(ship_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    ship = ship_service.get_by_id(ship_id)
    if ship is None:
        raise NotFoundError(not_found_message)
    if not isinstance(ship, Ship):
        raise TypeError(invalid_response_message)
    return ship_service.deactivate(ship_id)

@router.post("/filter", response_model=List[BaseShipSchema])
def filter_ship(data: FilterInput, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    return ship_service.filter_all(filters=data)