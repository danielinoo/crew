from typing import Annotated, List
from uuid import UUID
from fastapi import APIRouter, Depends
from models.customer import Customer
from service.user_service import UserService
from utility.dependencies import session_user, is_user_authorized
from schema.all_schemas import AllReservationInfo, CustomerReservationInfo, FilterInput, LoggedCustomerDetails, NewCustomerSchema, TotalCustomerSchema, UserSchema
from service.customer_service import CustomerService
from utility.exceptions import NotFoundError

router = APIRouter(prefix="/customers", tags=["customers"])

service_user = UserService()
service_customer = CustomerService()

@router.get("/me", response_model=LoggedCustomerDetails)
def get_logged_customer(session: session_user):
    customer = service_customer.get_by_id(session.id)
    if not customer:
        raise NotFoundError("Customer not found")
    return service_customer.get_logged_customer_details(session.id)

@router.get("/reservations", response_model=List[AllReservationInfo])
def get_logged_customer_reservations(session: session_user):
    customer = service_customer.get_by_id(session.id)
    if not customer:
        raise NotFoundError("Customer not found")
    if not isinstance(customer, Customer):
        raise TypeError("Invalid response")
    return service_customer.get_reservations_list(session.id)

@router.get("/{customer_id}/reservations", response_model=List[CustomerReservationInfo])
def get_reservations(customer_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    customer = service_customer.get_by_id(customer_id)
    if not customer:
        raise NotFoundError("Customer not found")
    if not isinstance(customer, Customer):
        raise TypeError("Invalid response")
    return service_customer.query_lite_res(customer_id)

@router.get("/{customer_id}", response_model=TotalCustomerSchema)
def get_customer(customer_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    return service_customer.get_customer_details(customer_id)

@router.put("/", response_model=LoggedCustomerDetails)
def update_customer(session: session_user, updatedCustomer: NewCustomerSchema):
    return service_customer.put_update(session.id, updatedCustomer)

# not used yet
@router.delete("/{customer_id}")
def delete_customer(customer_id: UUID):
    return service_user.deactivate(customer_id)

@router.post("/filter/reservations", response_model=List[AllReservationInfo])
def search_reservations(data: FilterInput, session: session_user):
    # Recupera il customer loggato
    customer = service_customer.get_by_id(session.id)
    if not customer:
        raise NotFoundError("Customer not found")
    if not isinstance(customer, Customer):
        raise TypeError("Invalid response from get_by_id")
    # Ora customer.id è un UUID valido
    return service_customer.get_filter_reservations_list(customer=customer.id, filters=data)
