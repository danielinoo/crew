from typing import Annotated, List
from uuid import UUID
from fastapi import APIRouter, Depends
from utility.dependencies import is_user_authorized, session_user
from schema.all_schemas import BaseCruiseSchema, CruiseCreationSchema, AllCruiseInfo, CruiseUpdateResponse, CruiseUpdateSchema, DepArrSchema, UserSchema
from service.cruise_service import CruiseService
from utility.exceptions import NotFoundError

router = APIRouter(
    prefix="/cruise",
    tags=["cruise"]
)

cruise_service = CruiseService()

#lista di crociere, no parametri passati
@router.get("", response_model=List[BaseCruiseSchema])
def get_cruise_list():
    return cruise_service.get_list()

@router.get("/summary")
def cruise_summary():
    return cruise_service.get_cruise_summary()

#cerca crociera per id
@router.get("/{cruise_id}", response_model=AllCruiseInfo)  
def get_cruise(cruise_id: UUID):
    #se è null ritorna errore
    cruise = cruise_service.get_by_id(cruise_id)
    if cruise is None:
        raise NotFoundError("Cruise not found")
    return cruise

#aggiungi una crociera
#middleware:
    #session_user : esistere nel db + non è expired
    #authorization : è tipo admin
@router.post("", response_model=CruiseCreationSchema)
def create_cruise(cruise: CruiseCreationSchema, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    return cruise_service.add(cruise)

#aggiorna un crociera (qualsiasi attr.)
#middleware autorizzazione
@router.put("/{cruise_id}", response_model=CruiseUpdateResponse) 
def update_cruise(data: CruiseUpdateSchema, cruise_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    cruise = cruise_service.get_by_id(cruise_id)
    print(f"\n\n\n\n\n\n\n\n CRUISEUPDATESCHEMA: {data} \n\n\n\n\n\n\n")
    if cruise is None:
        raise NotFoundError("Cruise not found")
    return cruise_service.put_update(cruise_id, data)

#cancella una crociera (non dal db, non fa una delete ma una patch per "annullarla")
#middleware autorizzazione
@router.delete("/{cruise_id}", response_model=AllCruiseInfo)
def delete_cruise(cruise_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    cruise = cruise_service.get_by_id(cruise_id)
    if cruise is None:
        raise NotFoundError("Cruise not found")
    return cruise_service.deactivate(cruise_id)

#cerca crociera per itinerario
@router.get("/get_by_itinerary/{itinerary_name}", response_model=List[AllCruiseInfo])
def get_cruise_by_itinerary(itinerary_name: str):
    return cruise_service.get_by_itinerary(itinerary_name)

@router.put("/add_destinations/{cruise_id}", response_model=BaseCruiseSchema) 
def add_destinations(cruise_id: UUID, data: DepArrSchema, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    cruise = cruise_service.get_by_id(cruise_id)
    if cruise is None:
        raise NotFoundError("Cruise not found")
    return cruise_service.add_destination(cruise_id, data.arrive, data.departure, data.destination_id)