from typing import Annotated, List
from uuid import UUID
from fastapi import APIRouter, Depends
from models.destination import Destination
from service.place_service import PlaceService
from utility.dependencies import session_user, is_user_authorized
from schema.all_schemas import AllDestinationInfo, BaseDestinationSchema, DestinationCreationSchema, DestinationDetails, DestinationLimitInfo, DestinationMapData, DestinationUpdateSchema, FilterInput, PlaceList, SearchDestinations, UserSchema, PlaceBase
from service.destination_service import DestinationService
from utility.exceptions import NotFoundError

router = APIRouter(
    prefix="/destination",
    tags=["destination"]
)

destination_service = DestinationService()
place_service = PlaceService()

not_found_message = "Destination not found"
invalid_response_message = "Invalid response"

@router.get("", response_model=List[BaseDestinationSchema]) 
def get_destination_list():
    return destination_service.get_list()

@router.get("/limitInfo", response_model=List[DestinationLimitInfo]) 
def get_limit_list():
    return destination_service.get_list()

@router.get("/map", response_model=List[DestinationMapData])
def get_map_data():
    return destination_service.get_map_data()

@router.get("/{destination_id}", response_model=AllDestinationInfo)  
def get_destination(destination_id: UUID):
    destination = destination_service.get_by_id(destination_id)
    if destination is None:
        raise NotFoundError(not_found_message)
    return destination

@router.get("/details/{destination_id}", response_model=DestinationDetails)  
def get_destination_details(destination_id: UUID):
    destination = destination_service.get_destination_details(destination_id)
    if destination is None:
        raise NotFoundError(not_found_message)
    return destination

@router.get("/{destination_id}/places", response_model=List[PlaceList])
def get_list_places(destination_id: UUID):
    destination = destination_service.get_by_id(destination_id)
    if destination is None:
        raise NotFoundError(not_found_message)
    if not isinstance(destination, Destination):
        raise TypeError(invalid_response_message)
    places = place_service.list_places(destination_id)
    if places is None:
        raise NotFoundError("Places not found")
    return places

@router.post("", response_model=AllDestinationInfo)
def create_destination(destination: DestinationCreationSchema, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    return destination_service.add_dest(destination)

@router.put("/{destination_id}", response_model=AllDestinationInfo) 
def update_destination(destination_data: DestinationUpdateSchema, destination_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    destination = destination_service.get_by_id(destination_id)
    if destination is None:
        raise NotFoundError(not_found_message)
    if not isinstance(destination, Destination):
        raise TypeError(invalid_response_message)
    return destination_service.put_update(destination_id, destination_data)

@router.delete("/{destination_id}", response_model=AllDestinationInfo)
def delete_destination(destination_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    destination = destination_service.get_by_id(destination_id)
    if destination is None:
        raise NotFoundError(not_found_message)
    if not isinstance(destination, Destination):
        raise TypeError(invalid_response_message)
    return destination_service.deactivate(destination_id)

@router.post("/search", response_model=List[DestinationMapData])
def search_destination(data: SearchDestinations):
    return destination_service.search_destinations(filters=data)

@router.post("/filter", response_model=List[BaseDestinationSchema])
def filter_destination(data:FilterInput, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    return destination_service.filter_all(filters=data)