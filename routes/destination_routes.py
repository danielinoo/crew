from typing import Annotated, List
from uuid import UUID
from fastapi import APIRouter, Depends
from utility.dependencies import session_user, is_user_authorized
from schema.all_schemas import AllDestinationInfo, BaseDestinationSchema, DestinationCreationSchema, DestinationListPlaces, DestinationUpdateSchema, FilterInput, SearchDestinations, UserSchema
from service.destination_service import DestinationService
from utility.exceptions import NotFoundError


router = APIRouter(
    prefix="/destination",
    tags=["destination"]
)

destination_service = DestinationService()

@router.get("", response_model=List[BaseDestinationSchema]) 
def get_destination_list():
    return destination_service.get_list()

@router.get("/{destination_id}", response_model=AllDestinationInfo)  
def get_destination(destination_id: UUID):
    destination = destination_service.get_by_id(destination_id)
    if destination is None:
        raise NotFoundError("Destination not found")
    return destination

@router.get("/{destination_id}/places", response_model=DestinationListPlaces)  
def get_list_places(destination_id: UUID):
    destination = destination_service.list_places(destination_id)
    if destination is None:
        raise NotFoundError("Destination not found")
    return destination

@router.post("", response_model=DestinationCreationSchema)
def create_destination(cruise: DestinationCreationSchema, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    return destination_service.add(cruise)

@router.put("/{destination_id}", response_model=AllDestinationInfo) 
def update_destination(cruise_data: DestinationUpdateSchema, destination_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    cruise = destination_service.get_by_id(destination_id)
    if cruise is None:
        raise NotFoundError("Destination not found")
    return destination_service.put_update(destination_id, cruise_data)

@router.delete("/{destination_id}", response_model=AllDestinationInfo)
def delete_destination(destination_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    cruise = destination_service.get_by_id(destination_id)
    if cruise is None:
        raise NotFoundError("Destination not found")
    return destination_service.deactivate(destination_id)


@router.post("/filter", response_model=List[BaseDestinationSchema])
def filter_destination(data:FilterInput):
    return destination_service.filter_all(filters=data)


@router.post("/search", response_model=List[BaseDestinationSchema])
def search_destination(data:SearchDestinations):
    return destination_service.search_destinations(filters=data)