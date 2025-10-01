from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException #apirouter serve per creare un gruppo di endpoint , Depends serve per gestire dipendenze
from utility.dependencies import is_user_authorized, session_user


from service.ship_service import ShipService
from utility.dependencies import is_user_authorized

from schema.all_schemas import ListCabinShip, NewCabinSchema, CabinAllInfo, UserSchema
from service.cabin_service import CabinService
from utility.exceptions import DuplicatedError, NotFoundError

router = APIRouter(prefix="/cabin",tags=["cabin"],
)

cabin_service = CabinService()
ship_service = ShipService()

@router.get("/")
def list_cabins():
    return cabin_service.get_list()

@router.get("/{cabin_id}",response_model=CabinAllInfo)
def get_cabin(cabin_id: UUID):
    cabin = cabin_service.get_by_id(cabin_id)
    if not cabin:
        raise HTTPException(status_code=404, detail="Cabin not found")
    return cabin

# lista cabine per id ship
@router.get("/ship/{ship_id}/cabins",response_model=ListCabinShip)
def get_list_cabin(ship_id: UUID):
    ship = ship_service.get_by_id(ship_id)
    if ship is None:
        raise NotFoundError("Ship not found")
    cabinList = cabin_service.get_list_cabin(ship)
    return cabinList

@router.post("/")
def create_cabin(cabin_data: NewCabinSchema):
    if cabin_service.check_unique_constr(cabin_data.ship_id, cabin_data.num):
        raise DuplicatedError("Cabin already exists")
    return cabin_service.add(cabin_data)

@router.delete("/{cabin_id}")
def delete_cabin(cabin_id: UUID , authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    deleted_cabin = cabin_service.deactivate(cabin_id)
    
    if deleted_cabin == None:
        raise HTTPException(status_code=404, detail="Cabin not found")
    return deleted_cabin

@router.put("/{cabin_id}")
def update_cabin(cabin_id: UUID, cabin_data: NewCabinSchema, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    cabin = cabin_service.put_update(cabin_id, cabin_data)
    if not cabin:
        raise HTTPException(status_code=404, detail="Cabin not found")
    return cabin