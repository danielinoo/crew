from typing import Annotated, List
from uuid import UUID
from fastapi import APIRouter, Depends
from utility.dependencies import session_user, is_user_authorized
from schema.all_schemas import AllDestinationInfo, BaseDestinationSchema, DestinationCreationSchema, DestinationUpdateSchema, UserSchema
from service.destination_service import DestinationService
from utility.exceptions import NotFoundError


router = APIRouter(
    prefix="/destination",
    tags=["destination"]
)

destination_service = DestinationService()

@router.get("", response_model=List[BaseDestinationSchema]) 
def get_cruise_list():
    return destination_service.get_list()

@router.get("/{destination_id}", response_model=AllDestinationInfo)  
def get_cruise(destination_id: UUID):
    destination = destination_service.get_by_id(destination_id)
    if destination is None:
        raise NotFoundError("Destinazione non trovata")
    return destination

@router.post("", response_model=DestinationCreationSchema)
def create_cruise(cruise: DestinationCreationSchema, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    return destination_service.add(cruise)

@router.put("/{destination_id}", response_model=AllDestinationInfo) 
def update_cruise(cruise_data: DestinationUpdateSchema, destination_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    cruise = destination_service.get_by_id(destination_id)
    if cruise is None:
        raise NotFoundError("Destinazione non trovata")
    return destination_service.put_update(destination_id, cruise_data)

@router.delete("/{destination_id}", response_model=AllDestinationInfo)
def delete_cruise(destination_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    cruise = destination_service.get_by_id(destination_id)
    if cruise is None:
        raise NotFoundError("Destinazione non trovata")
    return destination_service.deactivate(destination_id)
