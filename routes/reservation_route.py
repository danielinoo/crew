from typing import Annotated, List
from uuid import UUID
from fastapi import APIRouter, Depends 
from schema.all_schemas import  CabinReservations, CabinReservationsStats, FilterInput, ReservationDetailsSchema, ReservationFilterRequest,  ReservationMarketingResponse, ReservationStats, ReservationSummarySchema, UserSchema
from utility.dependencies import session_user, is_user_authorized
from .cruise_routes import cruise_service
from schema.all_schemas import BaseReservationSchema
from service.reservation_service import ReservationService
from utility.exceptions import Forbidden, NotFoundError

router = APIRouter(prefix="/reservation", tags=["reservation"])

service = ReservationService()

cruise_not_found_message = "Cruise not found"
reservation_not_found_message = "Reservation not found"
invalid_response_message = "Invalid response"

@router.get("", response_model=ReservationMarketingResponse)
def get_reservation_list(session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))] , skip: int = 0, limit: int = 100):
    return service.get_list_marketing(skip = skip, limit = limit)

@router.get("/stats", response_model=ReservationStats)
def get_reservation_stats(session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    return service.get_reservation_stats()

@router.get("/cabinsStats/{cruise_id}", response_model=CabinReservationsStats)
def get_cabin_reservations_stats(cruise_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    if cruise_service.get_by_id(cruise_id) is None: raise NotFoundError(cruise_not_found_message)
    return service.get_cabin_res_stats(cruise_id)

@router.get("/cabins/{cruise_id}", response_model=CabinReservations)
def get_cabin_reservations(cruise_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    if cruise_service.get_by_id(cruise_id) is None: raise NotFoundError(cruise_not_found_message)
    return service.get_cabin_reservations(cruise_id)

@router.get("/summary", response_model=List[ReservationSummarySchema])
def get_reservation_summary(session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    return service.get_reservation_summary()

@router.get("/{reservation_id}", response_model=ReservationDetailsSchema)
def get_reservation(session: session_user, reservation_id: UUID):
    res = service.get_reservation_details(reservation_id)
    if not res:
        raise NotFoundError(reservation_not_found_message)
    return res

@router.delete("/{reservation_id}")
def delete_reservation(reservation_id: UUID, session: session_user):
    reservation = service.get_by_id(reservation_id)
    if reservation is None:
        raise NotFoundError(reservation_not_found_message) 
    if session.id == reservation.customer_id or session.type_user == "admin":
        cancelled_reservation = service.cancel_reservation(reservation_id)
    if not cancelled_reservation:
        raise NotFoundError(reservation_not_found_message)
    return {"success": True}

@router.post("/", response_model=UUID)
def create_reservation(reservation: BaseReservationSchema, session: session_user):
    if session.type_user != "customer":
        raise Forbidden("Admin can't make reservations")
    cruise = cruise_service.get_by_id(reservation.cruise_id)
    if cruise is None:
        raise NotFoundError(cruise_not_found_message)
    return service.make_reservation(session.id, reservation)

@router.post("/filter", response_model=ReservationMarketingResponse)
def search_reservations(reservations: ReservationFilterRequest, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    return service.filter_marketing(reservations.cruise_id, skip=reservations.skip, limit=reservations.limit)     

@router.post("/summary/filter", response_model=List[ReservationSummarySchema])
def search_reservations(data: FilterInput, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    return service.filter_summary(data)