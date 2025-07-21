from typing import Annotated
from uuid import UUID
from dependency_injector.wiring import Provide  #Provide: serve per indicare quale dipendenza (es. un service) dev'essere iniettata automaticamente
from fastapi import APIRouter, Depends, HTTPException, Response, Request #apirouter serve per creare un gruppo di endpoint , Depends serve per gestire dipendenze


from schema.user_schema import UserSchema
from utility.dependencies import session_user, is_user_authorized
from utility.container import Container

from schema.cabin_schema import NewCabinSchema, CabinDB
from service.cabin_service import CabinService

router = APIRouter(prefix="/cabin",tags=["cabin"],
)

cabin_service = CabinService()


@router.get("/")
def list_cabins():
    return cabin_service.get_list()



@router.get("/{cabin_id}")
def get_cabin(cabin_id: UUID):
    cabin = cabin_service.get_by_id(cabin_id)
    if not cabin:
        raise HTTPException(status_code=404, detail="Cabin not found")
    return cabin


@router.post("/")
def create_cabin(cabin_data: NewCabinSchema):
    # newCabinDB : CabinDB = CabinDB(**cabin_data.model_dump())
    # print(f"\n\n\n\n\n New cambin : {newCabinDB.model_dump()}")
    return cabin_service.add(cabin_data)

@router.delete("/{cabin_id}")
def delete_cabin(cabin_id: UUID , authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    deleted_cabin = cabin_service.deactivate(cabin_id)
    
    if deleted_cabin == None:
        raise HTTPException(status_code=404, detail="Cabin not found")
    return deleted_cabin



@router.put("/{cabin_id}")
def update_cabin(cabin_id: UUID, cabin_data: NewCabinSchema, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    cabin = cabin_service.put_update(cabin_id, cabin_data)
    if not cabin:
        raise HTTPException(status_code=404, detail="Cabin not found")
    return cabin