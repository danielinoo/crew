from uuid import UUID
from dependency_injector.wiring import Provide  #Provide: serve per indicare quale dipendenza (es. un service) dev'essere iniettata automaticamente
from fastapi import APIRouter, Depends, HTTPException, Response, Request #apirouter serve per creare un gruppo di endpoint , Depends serve per gestire dipendenze

from utility.dependencies import session_user
from utility.container import Container

from schema.all_schemas import BaseReservationSchema
from service.reservation_service import ReservationService

router = APIRouter(prefix="/reservation",tags=["reservation"],
)


service = ReservationService()

@router.get("/",response_model=list[BaseReservationSchema])
def get_all_reservations(session : session_user):
    return service.get_list()


@router.get("/{reservation_id}", response_model=BaseReservationSchema)
def get_reservation(session : session_user,reservation_id: UUID):
    res = service.get_by_id(reservation_id)
    if not res:
        raise HTTPException(status_code=404, detail="Reservation not found")
    return res


@router.delete("/{reservation_id}")
def delete_reservation(session : session_user,reservation_id: UUID):
    delRes = service.remove_by_id(reservation_id)
    return delRes

@router.post("/")
def create_reservation(reservation: BaseReservationSchema):
    return service.add(reservation)
#come prenoto le cabine mettendo tutto in una unica funzione (crea prenotazione)?

@router.put("/{reservation_id}", response_model=BaseReservationSchema)
def update_reservation(session : session_user,reservation_id: str, updated_data: BaseReservationSchema):
    return service.put_update(reservation_id, updated_data)

