from typing import Annotated, List
from uuid import UUID
from fastapi import APIRouter, Depends
from utility.dependencies import is_user_authorized, session_user
from schema.all_schemas import BaseCruiseSchema, CruiseCreationSchema, AllCruiseInfo, CruiseFiltersSchema, CruiseListData, CruiseUpdateResponse, CruiseUpdateSchema, DepArrSchema, UserSchema
from service.cruise_service import CruiseService
from utility.exceptions import NotFoundError

router = APIRouter(
    prefix="/cruise",
    tags=["cruise"]
)

cruise_service = CruiseService()

@router.get("", response_model=List[CruiseListData])
def get_cruise_list():
    cruise_list = cruise_service.get_cruise_list()
    print(cruise_list[0])
    return cruise_list

@router.get("/summary")
def cruise_summary():
    return cruise_service.get_cruise_summary()

@router.get("/{cruise_id}", response_model=AllCruiseInfo)  
def get_cruise(cruise_id: UUID):
    cruise = cruise_service.get_by_id(cruise_id)
    if cruise is None:
        raise NotFoundError("Cruise not found")
    return cruise

@router.post("", response_model=CruiseCreationSchema)
def create_cruise(cruise: CruiseCreationSchema, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    return cruise_service.add(cruise)

@router.put("/{cruise_id}", response_model=CruiseUpdateResponse) 
def update_cruise(data: CruiseUpdateSchema, cruise_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    cruise = cruise_service.get_by_id(cruise_id)
    if cruise is None:
        raise NotFoundError("Cruise not found")
    return cruise_service.put_update(cruise_id, data)

@router.delete("/{cruise_id}", response_model=AllCruiseInfo)
def delete_cruise(cruise_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    cruise = cruise_service.get_by_id(cruise_id)
    if cruise is None:
        raise NotFoundError("Cruise not found")
    return cruise_service.deactivate(cruise_id)

@router.get("/get_by_itinerary/{itinerary_name}", response_model=List[AllCruiseInfo])
def get_cruise_by_itinerary(itinerary_name: str):
    return cruise_service.get_by_itinerary(itinerary_name)

@router.put("/add_destinations/{cruise_id}", response_model=BaseCruiseSchema) 
def add_destinations(cruise_id: UUID, data: DepArrSchema, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    cruise = cruise_service.get_by_id(cruise_id)
    if cruise is None:
        raise NotFoundError("Cruise not found")
    return cruise_service.add_destination(cruise_id, data.arrive, data.departure, data.id)

@router.get("/filtered_cruises")
def search_filtered_cruises(data: CruiseFiltersSchema):
    filtered_cruises = cruise_service.search_filtered_cruises(data.selected_name_itinerary, data.selected_date_start, data.selected_date_end, data.selected_cruise_type, data.selected_gradoconf)
    #per ogni cruise in filtered_cruises ->
    # mandatory_filters = cruise_service.cheapest_cabins_options(data.num_guests, data.num_cabins)
    return 