from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException #apirouter serve per creare un gruppo di endpoint , Depends serve per gestire dipendenze

from schema.all_schemas import ReservationOut, UserSchema, ReservationSchema
from utility.dependencies import session_user,is_user_authorized
from utility.container import Container

from .cruise_routes import cruise_service
from .ship_routes import ship_service


from schema.all_schemas import BaseReservationSchema
from service.reservation_service import ReservationService
from utility.exceptions import NotFoundError, ValidationError

router = APIRouter(prefix="/reservation",tags=["reservation"],
)

service = ReservationService()

@router.get("/")
def get_all_reservations(session : session_user ,authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    return service.get_list()

@router.get("/summary")
def get_reservation_summary(session : session_user ,authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    return service.get_reservation_summary()
            


@router.get("/{reservation_id}", response_model=ReservationSchema)
def get_reservation(session : session_user,reservation_id: UUID):
    res = service.get_by_id(reservation_id)
    if not res:
        raise HTTPException(status_code=404, detail="Reservation not found")
    return res


@router.delete("/{reservation_id}")
def delete_reservation(session : session_user,reservation_id: UUID):
    delRes = service.deactivate(reservation_id)
    return delRes

@router.post("/")
def create_reservation(reservation: BaseReservationSchema, type_cabins: str):
    #recupero crociera dal body
    if reservation.num_places <= 0:
        raise ValidationError("Number of places to be booked is 0")
    cruise = cruise_service.get_by_id(reservation.cruise_id)
    if not cruise:
        raise NotFoundError("Cruise not found")
    #recupero nave associata a crociera e controllo se esiste (in service)
    available_cabins = ship_service.get_cabins(cruise.ship.id, type_cabins, cruise.id)
    #ce ne sono abbastanza?
    #se no, errore
    if len(available_cabins) < reservation.num_places:
        raise ValidationError(f"Not enough cabins of type {type_cabins}") #va bene validationerror?
    reservation_obj =  service.add(reservation)
    return service.create_cab_res(reservation_obj.id, available_cabins)
     
@router.put("/{reservation_id}", response_model=BaseReservationSchema)
def update_reservation(session : session_user,reservation_id: str, updated_data: BaseReservationSchema):
    return service.put_update(reservation_id, updated_data)

