from typing import List
from fastapi import APIRouter

from schema.cruise_schema import CruiseSchema
from service.cruise_service import CruiseService

router = APIRouter(
    prefix="/cruise"
)

#PER TUTTE LE FUNZIONI: service deve essere passato? Per essere passata automaticamente c'è bisogno del dependency injection

#lista di crociere, no parametri passati
@router.get("", response_model=List[CruiseSchema])
def get_cruise_list(service: CruiseService):
    return service.getlist()

#cerca crociera per id
@router.get("/{cruise_id}", response_model=CruiseSchema)
def get_cruise(cruise_id: int, service: CruiseService):

    return service.get_by_id(cruise_id)

#cerca crociera per itinerario
@router.get("/{itinerary_name}", response_model=List[CruiseSchema])
def get_cruise_by_itinerary(itinerary_name: str, service: CruiseService):
    return service.get_by_itinerary(itinerary_name)

#posso creare una rotta per cui, data una determinata crociera, cerco la nave a cui è associata e (esempio) il suo grado comfort?

#aggiunta crociere + update crociere devono controllare i permessi dell'utente, deve essere loggato e avere ruolo gestore