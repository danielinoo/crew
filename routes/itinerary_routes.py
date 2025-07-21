from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends

from schema.schemas import AllItineraryInfo, ItineraryCreationSchema, ItineraryUpdateSchema
from schema.user_schema import UserSchema
from service.itinerary_service import ItineraryService
from utility.dependencies import is_user_authorized, session_user
from utility.exceptions import NotFoundError


router = APIRouter(
    prefix="/itinerary",
    tags=["itinerary"]
)

itinerary_service = ItineraryService()

@router.get("")#response_model=List[BaseItinerarySchema]
def get_itinerary_list():
    return itinerary_service.get_list()

@router.get("/{itinerary_id}", response_model=AllItineraryInfo)
def get_itinerary(itinerary_id: UUID):
    itinerary = itinerary_service.get_by_id(itinerary_id)
    if itinerary is None:
        raise NotFoundError("Itinerario non trovato")
    return itinerary

@router.post("", response_model=ItineraryCreationSchema)
def create_itinerary(itinerary: ItineraryCreationSchema, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    return itinerary_service.add(itinerary)

@router.put("/{itinerary_id}", response_model=AllItineraryInfo)
def update_itinerary(itinerary_data: ItineraryUpdateSchema, itinerary_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    itinerary = itinerary_service.get_by_id(itinerary_id)
    if itinerary is None:
        raise NotFoundError("Itinerario non trovato")
    return itinerary_service.put_update(itinerary_id, itinerary_data)

@router.delete("/{itinerary_id}", response_model=AllItineraryInfo)
def delete_itinerary(itinerary_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    itinerary = itinerary_service.get_by_id(itinerary_id)
    if itinerary is None:
        raise NotFoundError("Itinerario non trovato")
    return itinerary_service.deactivate(itinerary_id)
