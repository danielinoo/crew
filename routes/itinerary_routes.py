from typing import Annotated, List, Optional
from uuid import UUID
from fastapi import APIRouter, Body, Depends
from models.itinerary import Itinerary
from schema.all_schemas import AllItineraryInfo, BaseItinerarySchema, FilterInput, ItineraryLimitInfo, ItineraryUpdateSchema, ReservationsChart, SummaryItinerary,  UserSchema, NewItinerary
from service.itinerary_service import ItineraryService
from utility.dependencies import is_user_authorized, session_user
from utility.exceptions import NotFoundError

router = APIRouter(
    prefix="/itinerary",
    tags=["itinerary"]
)

itinerary_service = ItineraryService()

not_found_message = "Itinerary not found"

@router.get("", response_model=List[BaseItinerarySchema])
def get_itinerary_list_with_destinations():
    return itinerary_service.get_all_itineraries()

@router.get("/limitInfo", response_model=List[ItineraryLimitInfo])
def get_itinerary_list():
    return itinerary_service.get_list_active()

@router.get("/summary", response_model=List[SummaryItinerary])
def get_itinerary_summary():
    return itinerary_service.get_summary()

@router.post("/summary/search", response_model=List[SummaryItinerary])
def get_itinerary_summary(text: Optional[str] = Body(None)):
    return itinerary_service.get_summary(text)

@router.get("/reservations_chart", response_model=List[ReservationsChart])
def get_continents_reservations(session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    return itinerary_service.get_continents_reservations() 

@router.get("/{itinerary_id}", response_model=AllItineraryInfo)
def get_itinerary(itinerary_id: UUID):
    itinerary = itinerary_service.get_by_id(itinerary_id)
    if itinerary is None:
        raise NotFoundError(not_found_message)
    return itinerary

@router.post("", response_model=BaseItinerarySchema)
def create_itinerary(itinerary: NewItinerary, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    return itinerary_service.add(itinerary)

@router.put("/{itinerary_id}", response_model=AllItineraryInfo)
def update_itinerary(itinerary_data: ItineraryUpdateSchema, itinerary_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    itinerary = itinerary_service.get_by_id(itinerary_id)
    if itinerary is None:
        raise NotFoundError(not_found_message)
    if not isinstance(itinerary, Itinerary):
        raise TypeError("Invalid response")
    return itinerary_service.put_update(itinerary_id, itinerary_data)

@router.delete("/{itinerary_id}", response_model=AllItineraryInfo)
def delete_itinerary(itinerary_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    itinerary = itinerary_service.get_by_id(itinerary_id)
    if itinerary is None:
        raise NotFoundError(not_found_message)
    if not isinstance(itinerary, Itinerary):
        raise TypeError("Invalid response")
    return itinerary_service.deactivate(itinerary_id)

@router.put("/add_destination/{itinerary_id}", response_model=AllItineraryInfo)
def add_destination(itinerary_id: UUID, destination_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    return itinerary_service.add_destination(itinerary_id, destination_id)

@router.put("/remove_destination/{itinerary_id}", response_model=bool)
def remove_destination(itinerary_id: UUID, destination_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    return itinerary_service.remove_destination(itinerary_id, destination_id)

@router.post("/filter", response_model=List[BaseItinerarySchema])
def filter_itinerary(data: FilterInput, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    return itinerary_service.filter_all(filters=data)