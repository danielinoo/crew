from typing import List
from fastapi import APIRouter
from utility.dependencies import session_user
from schema.cruise_schema import *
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
    return cruise_service.get_cruise_list()

#cerca crociera per id
@router.get("/{cruise_id}", response_model=AllCruiseInfo)  
def get_cruise(cruise_id: UUID):
    #se è null ritorna errore
    cruise = cruise_service.get_by_id(cruise_id)
    if cruise is None:
        raise NotFoundError("Crociera non trovata")
    return cruise

#cerca crociera per itinerario
@router.get("/get_by_itinerary/{itinerary_name}", response_model=List[AllCruiseInfo])
def get_cruise_by_itinerary(itinerary_name: str):
    return cruise_service.get_by_itinerary(itinerary_name)

#posso creare una rotta per cui, data una determinata crociera, cerco la nave a cui è associata e (esempio) il suo grado comfort?

#aggiunta crociere + update crociere devono controllare i permessi dell'utente, deve essere loggato e avere ruolo gestore

#aggiungi una crociera
#serve middleware per autenticare l'utente loggato che deve:
    #esistere nel db
    #non è expired
    #è tipo Gestore
@router.post("", response_model=CruiseCreationSchema) #cosa ritorno? 
def create_cruise(cruise: CruiseCreationSchema, session: session_user):
    return cruise_service.create_cruise(cruise)

#aggiorna un crociera (qualsiasi attr.)
#serve sempre middleware per auth
@router.patch("/{cruise_id}", response_model=CruiseCreationSchema) #cosa ritorno? 
def update_cruise(cruise_data: CruiseUpdateSchema, cruise_id: UUID):
    return cruise_service.update_cruise(cruise_id, cruise_data)

@router.delete("/{cruise_id}", response_model=CruiseUpdateSchema)
def delete_cruise(cruise_id: UUID):
    return cruise_service.delete_cruise(cruise_id)