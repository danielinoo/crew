from typing import Annotated, List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from models.customer import Customer
from service.user_service import UserService
from utility.dependencies import session_user, is_user_authorized
from schema.all_schemas import AllReservationInfo, CustomerReservationInfo, NewCustomerSchema,CustomerDB, TotalCustomerSchema, UserSchema

from service.customer_service import CustomerService
from models.user import User
from utility.exceptions import NotFoundError

router = APIRouter(prefix="/customers", tags=["customers"],
)

service_user = UserService()
service_customer = CustomerService()

@router.get("/reservations", response_model=List[AllReservationInfo])
def get_logged_customer_reservations(session: session_user):
    customer = service_customer.get_by_id(session.id)
    if not customer:
        raise NotFoundError("Customer not found")
    if not isinstance(customer, Customer):
        raise TypeError("Invalid response")
    return service_customer.get_reservations_list(session.id)

@router.get("/{customer_id}/reservations",response_model=List[CustomerReservationInfo])
def get_reservations(customer_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    customer = service_customer.get_by_id(customer_id)
    if not customer:
        raise NotFoundError("Customer not found")
    if not isinstance(customer, Customer):
        raise TypeError("Invalid response")
    return service_customer.query_lite_res(customer_id)

# not used
@router.get("/")
def get_customer_list(session : session_user ,authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    return service_customer.get_list()

@router.get("/{customer_id}", response_model=TotalCustomerSchema)
def get_customer(customer_id: UUID, session : session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    customer = service_customer.get_by_id(customer_id)
    if not customer:
        raise NotFoundError("Customer not found")
    if not isinstance(customer, Customer):
        raise TypeError("Invalid response")
    return service_customer.get_customer_details(customer_id)

# not used yet
@router.post("/{user_id}")
def create_customer(user_id: UUID, customer: NewCustomerSchema):
    #controllo che esiste l utente
    verify_user: User = service_user.get_by_id(user_id)
    if verify_user is None:
        raise ValueError("User not found")
    return service_customer.create(user_id,customer)

# not used yet
@router.put("/{id_customer}")
def update_customer(id_customer: UUID, session : session_user, NewCustomer : NewCustomerSchema):
    user : User= service_user.get_by_id(id_customer)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
        
    customer : CustomerDB= CustomerDB (
                id = id_customer,
                name_customer= NewCustomer.name_customer,
                surname = NewCustomer.surname,
                date_birth= NewCustomer.date_birth,
                address_customer= NewCustomer.address_customer,

        )
       
    updated_customer = service_customer.put_update(id_customer, customer)
        
    if updated_customer == None:
        return False
        
    return True

# not used yet
@router.delete("/{customer_id}")
def delete_customer(customer_id: UUID):
    return service_user.deactivate(customer_id)
