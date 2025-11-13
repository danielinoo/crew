from typing import Annotated, List
from uuid import UUID
from fastapi import APIRouter, Depends
from models.cruise import Cruise
from service.ship_service import ShipService
from utility.dependencies import is_user_authorized, session_user
from schema.all_schemas import BaseCruiseSchema, CabinDB, CabinsFiltersInput, CabinsListData, CruiseCreationSchema, AllCruiseInfo, CruiseFiltersInput, CruiseListData, CruiseSummary, CruiseUpdateSchema, DepArrInput, DepArrOutput, FilterInput, StatData, UserSchema, CruiseResponse
from service.cruise_service import CruiseService
from utility.exceptions import NotFoundError

router = APIRouter(
    prefix="/cruise",
    tags=["cruise"]
)

cruise_service = CruiseService()
ship_service = ShipService()

not_found_message = "Cruise not found"
invalid_response_message = "Invalid response"

@router.get("", response_model=List[CruiseListData])
def get_cruise_list():
    return cruise_service.get_cruise_list()

@router.get("/stat", response_model=StatData)
def get_stat():
    return cruise_service.get_stat()

@router.get("/summary", response_model=List[CruiseSummary])
def cruise_summary(session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    return cruise_service.get_cruise_summary()

@router.get("/{cruise_id}", response_model=AllCruiseInfo)  
def get_cruise(cruise_id: UUID):
    cruise = cruise_service.get_cruise_details(cruise_id)
    if cruise is None:
        raise NotFoundError(not_found_message)
    return cruise

@router.get("/depArr/{cruise_id}", response_model=List[DepArrOutput])
def get_dep_arr(cruise_id: UUID):
    cruise = cruise_service.get_by_id(cruise_id)
    if cruise is None:
        raise NotFoundError(not_found_message)
    if not isinstance(cruise, Cruise):
        raise TypeError(invalid_response_message)
    return cruise_service.get_depArr(cruise_id)

@router.post("", response_model=CruiseCreationSchema)
def create_cruise(cruise: CruiseCreationSchema, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    return cruise_service.create_cruise(cruise)

@router.put("/{cruise_id}", response_model=CruiseResponse) 
def update_cruise(data: CruiseUpdateSchema, cruise_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    cruise = cruise_service.get_by_id(cruise_id)
    if cruise is None:
        raise NotFoundError(not_found_message)
    if not isinstance(cruise, Cruise):
        raise TypeError(invalid_response_message)
    return cruise_service.cruise_update(cruise_id, data)

@router.delete("/{cruise_id}", response_model=CruiseResponse)
def delete_cruise(cruise_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    cruise = cruise_service.get_by_id(cruise_id)
    if cruise is None:
        raise NotFoundError(not_found_message)
    if not isinstance(cruise, Cruise):
        raise TypeError(invalid_response_message)
    return cruise_service.deactivate(cruise_id)

@router.put("/add_destinations/{cruise_id}", response_model=BaseCruiseSchema) 
def add_destinations(cruise_id: UUID, data: List[DepArrInput], session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    return cruise_service.add_destinations(cruise_id, data)

@router.delete("/remove_destinations/{cruise_id}", response_model=BaseCruiseSchema)
def remove_destinations(cruise_id: UUID, session: session_user, data: List[UUID], authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    return cruise_service.delete_destinations(cruise_id, data)

@router.post("/filtered_cruises", response_model=List[CruiseListData])
def search_filtered_cruises(data: CruiseFiltersInput):
    return cruise_service.search_filtered_cruises(data.num_guests, data.num_cabins, data.name_itinerary, data.date_start, data.date_end, data.cruise_type, data.gradoconf)

@router.post("/filter", response_model=List[BaseCruiseSchema])
def search_cruises(data: FilterInput, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    return cruise_service.filter_cruises(filters= data)

@router.get("/get_available_cabins/{cruise_id}", response_model=CabinsListData)
def get_cabins_by_cruise_id(cruise_id: UUID):
    cruise = cruise_service.get_by_id(cruise_id)
    if not cruise: 
        raise NotFoundError(not_found_message)
    if not isinstance(cruise, Cruise):
        raise TypeError(invalid_response_message)
    return ship_service.get_cabins(cruise.ship_id, cruise_id)       

@router.post("/filtered_cabins/{cruise_id}", response_model=List[CabinDB])
def get_filtered_cabins(cruise_id: UUID, data: CabinsFiltersInput):
    cruise = cruise_service.get_by_id(cruise_id)
    if not cruise: 
        raise NotFoundError(not_found_message)
    if not isinstance(cruise, Cruise):
        raise TypeError(invalid_response_message)
    return ship_service.get_filtered_cabins(cruise.ship_id, cruise_id, data.singola, data.doppia, data.famigliare, data.min_price, data.max_price)