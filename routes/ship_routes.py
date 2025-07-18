from typing import Annotated, List
from uuid import UUID
from fastapi import APIRouter, Depends

from schema.ship_schema import AllShipInfo, BaseShipSchema, ShipCreationSchema, ShipUpdateSchema
from schema.user_schema import UserSchema
from service.ship_service import ShipService
from utility.dependencies import is_user_authorized, session_user
from utility.exceptions import NotFoundError


router = APIRouter(
    prefix="/ship",
    tags=["ship"]
)

ship_service = ShipService()

#lista di navi 
@router.get("", response_model=List[BaseShipSchema])
def get_ship_list():
    return ship_service.get_list()

#get by id
@router.get("/{ship_id}", response_model=AllShipInfo)
def get_ship(ship_id: UUID):
    ship = ship_service.get_by_id(ship_id)
    if ship is None:
        raise NotFoundError("Crociera non trovata")
    return ship

#create
@router.post("", response_model=ShipCreationSchema)
def create_ship(ship: ShipCreationSchema, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="Gestore"))]):
    return ship_service.add(ship)

#update
@router.patch("/{ship_id}", response_model=AllShipInfo)
def update_ship(ship_data: ShipUpdateSchema, ship_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="Gestore"))]):
    ship = ship_service.get_by_id(ship_id)
    if ship is None:
        raise NotFoundError("Crociera non trovata")
    return ship_service.put_update(ship_id, ship_data)

#delete
@router.delete("/{ship_id}", response_model=AllShipInfo)
def delete_ship(ship_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="Gestore"))]):
    ship = ship_service.get_by_id(ship_id)
    if ship is None:
        raise NotFoundError("Crociera non trovata")
    return ship_service.deactivate(ship_id)