from typing import Annotated, List
from uuid import UUID
from fastapi import APIRouter, Depends 
from schema.all_schemas import FilterInput, ReservationDetailsSchema, ReservationSummarySchema, UserSchema
from utility.dependencies import get_current_user, session_user, is_user_authorized
from .cruise_routes import cruise_service
from schema.all_schemas import BaseReservationSchema
from service.reservation_service import ReservationService
from utility.exceptions import NotFoundError

router = APIRouter(prefix="/reservation", tags=["reservation"])

service = ReservationService()

@router.get("/summary", response_model=List[ReservationSummarySchema])
def get_reservation_summary(session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    return service.get_reservation_summary()

@router.get("/{reservation_id}", response_model=ReservationDetailsSchema)
def get_reservation(session: session_user, reservation_id: UUID):
    res = service.get_reservation_details(reservation_id)
    if not res:
        raise NotFoundError("Reservation not found")
    return res

# # da modificare
@router.delete("/{reservation_id}")
def delete_reservation(session: session_user, reservation_id: UUID):
    success = service.cancel_reservation(reservation_id)
    if not success:
        raise NotFoundError("Reservation not found")
    return {"success": True}

@router.post("/", response_model=UUID)
def create_reservation(reservation: BaseReservationSchema, current_user: session_user):
    print("\n\n\n\n\n RESERVATION INPUT", type(reservation))
    cruise = cruise_service.get_by_id(reservation.cruise_id)
    if not cruise:
        raise NotFoundError("Cruise not found")
    return service.make_reservation(current_user.id, reservation)
     
# da modificare
@router.put("/{reservation_id}", response_model=BaseReservationSchema)
def update_reservation(session: session_user, reservation_id: str, updated_data: BaseReservationSchema):
    return service.put_update(reservation_id, updated_data)

@router.post("/summary/filter", response_model=List[ReservationSummarySchema])
def search_reservations(data: FilterInput, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    return service.filter_summary(data)
