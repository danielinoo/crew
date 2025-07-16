from typing import List
from uuid import UUID
from fastapi import APIRouter, Path

from schema.ship_schema import AllShipInfo, BaseShipSchema, ShipCreationSchema
from service.ship_service import ShipService


router = APIRouter(
    prefix="/ship",
    tags=["ship"]
)

ship_service = ShipService()

#lista di navi 
@router.get("/get_all", response_model=List[BaseShipSchema])
def get_ship_list():
    return ship_service.get_ship_list()

#get by id
@router.get("/get_by_id/{ship_id}", response_model=AllShipInfo)
def get_ship(ship_id: UUID = Path(...)):
    return ship_service.get_by_id(ship_id)

#create
#@router.post("/create_ship", response_model=ShipCreationSchema)
#update

#delete