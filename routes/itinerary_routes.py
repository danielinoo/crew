from typing import Annotated, List
from uuid import UUID
from fastapi import APIRouter, Depends
from models.destination import Destination
from models.itinerary import Itinerary
from schema.all_schemas import AllItineraryInfo, BaseItinerarySchema, FilterInput, ItineraryReservations, ItineraryUpdateSchema,  UserSchema, newItinerany
from service.destination_service import DestinationService
from service.itinerary_service import ItineraryService
from utility.dependencies import is_user_authorized, session_user
from utility.exceptions import NotFoundError

router = APIRouter(
    prefix="/itinerary",
    tags=["itinerary"]
)

itinerary_service = ItineraryService()
destination_service = DestinationService()

@router.get("", response_model=List[BaseItinerarySchema])
def get_itinerary_list():
    return itinerary_service.get_list()

@router.get("/reservations", response_model=List[ItineraryReservations]) 
def get_reservations(session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    return itinerary_service.get_itinerary_reservation()

@router.get("/{itinerary_id}", response_model=AllItineraryInfo)
def get_itinerary(itinerary_id: UUID):
    itinerary = itinerary_service.get_by_id(itinerary_id)
    if itinerary is None:
        raise NotFoundError("Itinerary not found")
    return itinerary

@router.post("", response_model=BaseItinerarySchema)
def create_itinerary(itinerary: newItinerany, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    return itinerary_service.add(itinerary)

@router.put("/{itinerary_id}", response_model=AllItineraryInfo)
def update_itinerary(itinerary_data: ItineraryUpdateSchema, itinerary_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    itinerary = itinerary_service.get_by_id(itinerary_id)
    if itinerary is None:
        raise NotFoundError("Itinerary not found")
    if not isinstance(itinerary, Itinerary):
        raise TypeError("Invalid response")
    return itinerary_service.put_update(itinerary_id, itinerary_data)

@router.delete("/{itinerary_id}", response_model=AllItineraryInfo)
def delete_itinerary(itinerary_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    itinerary = itinerary_service.get_by_id(itinerary_id)
    if itinerary is None:
        raise NotFoundError("Itinerary not found")
    if not isinstance(itinerary, Itinerary):
        raise TypeError("Invalid response")
    return itinerary_service.deactivate(itinerary_id)

@router.put("/add_destination/{itinerary_id}", response_model=AllItineraryInfo)
def add_destination(itinerary_id: UUID, destination_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    itinerary = itinerary_service.get_by_id(itinerary_id)
    if itinerary is None:
        raise NotFoundError("Itinerary not found")
    if not isinstance(itinerary, Itinerary):
        raise TypeError("Invalid response")
    destination = destination_service.get_by_id(destination_id)
    if destination is None:
        raise NotFoundError("Destination not found")
    if not isinstance(destination, Destination):
        raise TypeError("Invalid response")
    return itinerary_service.add_destination(itinerary_id, destination_id)

@router.post("/filter", response_model=List[BaseItinerarySchema])
def filter_itinerary(data: FilterInput):
    return itinerary_service.filter_all(filters=data)