from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException 

from schema.all_schemas import ReservationDetailsSchema, UserSchema
from utility.dependencies import session_user, is_user_authorized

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

@router.get("/{reservation_id}", response_model=ReservationDetailsSchema)
def get_reservation(session : session_user,reservation_id: UUID):
    res = service.get_reservation_details(reservation_id)
    if not res:
        raise HTTPException(status_code=404, detail="Reservation not found")
    return res

@router.delete("/{reservation_id}")
def delete_reservation(session: session_user, reservation_id: UUID):
    success = service.cancel_reservation( reservation_id)
    if not success:
        raise HTTPException(status_code=404, detail="Reservation not found or could not be cancelled")
    return {"success": True}

# @router.post("/")
# def create_reservation(reservation: BaseReservationSchema, type_cabins: str):
#     if reservation.num_places <= 0:
#         raise ValidationError("Number of places to be booked is 0")
#     cruise = cruise_service.get_by_id(reservation.cruise_id)
#     if not cruise:
#         raise NotFoundError("Cruise not found")
#     available_cabins = ship_service.get_cabins(cruise.ship.id, cruise.id, type_cabins)
#     if len(available_cabins) < reservation.num_places:
#         raise ValidationError(f"Not enough cabins of type {type_cabins}") 
#     reservation_obj =  service.add(reservation)
#     return service.create_cab_res(reservation_obj.id, available_cabins)
     
@router.put("/{reservation_id}", response_model=BaseReservationSchema)
def update_reservation(session : session_user,reservation_id: str, updated_data: BaseReservationSchema):
    return service.put_update(reservation_id, updated_data)

@router.post("/")
def create_reservation(reservation: BaseReservationSchema, type_cabins: str):
    if reservation.num_places <= 0:
        raise ValidationError("Number of places to be booked is 0")
    cruise = cruise_service.get_by_id(reservation.cruise_id)
    if not cruise:
        raise NotFoundError("Cruise not found")
    available_cabins = ship_service.get_cabins(cruise.ship.id, cruise.id, type_cabins)
    if len(available_cabins) < reservation.num_places:
        raise ValidationError(f"Not enough cabins of type {type_cabins}") 
    reservation_obj =  service.add(reservation)
    return service.create_cab_res(reservation_obj.id, available_cabins)