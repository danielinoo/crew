from typing import Annotated
from uuid import UUID
from dependency_injector.wiring import Provide  #Provide: serve per indicare quale dipendenza (es. un service) dev'essere iniettata automaticamente
from fastapi import APIRouter, Depends, HTTPException, Response, Request #apirouter serve per creare un gruppo di endpoint , Depends serve per gestire dipendenze

from schema.user_schema import UserSchema
from utility.dependencies import session_user,is_user_authorized
from utility.container import Container

from schema.reservation_schema import BaseReservationSchema, ReservationSchema
from service.reservation_service import ReservationService

router = APIRouter(prefix="/reservation",tags=["reservation"],
)


service = ReservationService()

@router.get("/")
def get_all_reservations(session : session_user ,authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    return service.get_list()


@router.get("/{reservation_id}")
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
def create_reservation(reservation: ReservationSchema):
 return service.add(reservation)


@router.put("/{reservation_id}")
def update_reservation(session : session_user,reservation_id: str, updated_data: ReservationSchema):
    return service.put_update(reservation_id, updated_data)