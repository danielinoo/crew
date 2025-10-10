from typing import Annotated, List
from uuid import UUID
from fastapi import APIRouter, Depends
from service.ship_service import ShipService
from utility.dependencies import is_user_authorized, session_user
from schema.all_schemas import BaseCruiseSchema, CabinDB, CabinsFiltersInput, CabinsListData, CruiseCreationSchema, AllCruiseInfo, CruiseFiltersInput, CruiseListData, CruiseUpdateSchema, DepArrSchema, FilterInput, StatData, UserSchema, CruiseResponse
from service.cruise_service import CruiseService
from utility.exceptions import NotFoundError

router = APIRouter(
    prefix="/cruise",
    tags=["cruise"]
)

cruise_service = CruiseService()
ship_service = ShipService()

@router.get("", response_model=List[CruiseListData] )
def get_cruise_list():
    cruise_list = cruise_service.get_cruise_list()
    print(cruise_list[0])
    return cruise_list

@router.get("/stat", response_model=StatData)
def get_stat():
    return cruise_service.get_stat()



@router.get("/summary")
def cruise_summary():
    return cruise_service.get_cruise_summary()

@router.get("/{cruise_id}", response_model=AllCruiseInfo)  
def get_cruise(cruise_id: UUID):
    cruise = cruise_service.get_cruise_details(cruise_id)
    if cruise is None:
        raise NotFoundError("Cruise not found")
    print(cruise)
    return cruise

@router.post("", response_model=CruiseCreationSchema)
def create_cruise(cruise: CruiseCreationSchema, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    return cruise_service.add(cruise)


@router.put("/{cruise_id}", response_model=CruiseResponse) 
def update_cruise(data: CruiseUpdateSchema, cruise_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    cruise = cruise_service.get_by_id(cruise_id)
    
    if cruise is None:
        raise NotFoundError("Cruise not found")
    return cruise_service.put_update(cruise_id, data)

@router.delete("/{cruise_id}", response_model=CruiseResponse)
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

@router.post("/filtered_cruises", response_model=List[CruiseListData])
def search_filtered_cruises(data: CruiseFiltersInput):
    
    filtered_cruises = cruise_service.search_filtered_cruises(data.num_guests, data.num_cabins, data.name_itinerary, data.date_start, data.date_end, data.cruise_type, data.gradoconf)
    return filtered_cruises

@router.post("/filter", response_model=List[CruiseListData])
def search_cruises(data: FilterInput):
    return cruise_service.filter_cruises(filters= data)


@router.get("/get_available_cabins/{cruise_id}", response_model=CabinsListData)
def get_cabins_by_cruiseId(cruise_id: UUID):
    cruise = cruise_service.get_by_id(cruise_id)
    if not cruise: 
        raise NotFoundError("Cruise not found")
    available_cabins = ship_service.get_cabins(cruise.ship_id, cruise_id)    
    return available_cabins

@router.post("/filtered_cabins/{cruise_id}", response_model=List[CabinDB])
def get_filtered_cabins(cruise_id: UUID, data: CabinsFiltersInput):
    cruise = cruise_service.get_by_id(cruise_id)
    if not cruise: 
        raise NotFoundError("Cruise not found")
    available_cabins = ship_service.get_filtered_cabins(cruise.ship_id, cruise_id, data.singola, data.doppia, data.famigliare, data.min_price, data.max_price)
    return available_cabins
