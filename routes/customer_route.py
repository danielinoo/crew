from typing import Annotated, List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from models.customer import Customer
from service.user_service import UserService
from utility.dependencies import session_user, is_user_authorized
from schema.all_schemas import AllReservationInfo, CustomerReservationInfo, NewCustomerSchema,CustomerDB, TotalCustomerSchema ,UserSchema, BaseUser

from service.customer_service import CustomerService
from models.user import User

router = APIRouter(prefix="/customers", tags=["customers"],
)

service_user = UserService()
service_customer = CustomerService()


@router.get("/reservations", response_model=List[AllReservationInfo])
def get_logged_customer_reservation(session: session_user):
    customer_id = session.id
    return service_customer.get_reservations_list(customer_id)

@router.get("/{id}/reservations",response_model=List[CustomerReservationInfo])
def get_reservations(session : session_user ,id: UUID):
    return service_customer.query_lite_res(id)

@router.get("/")
def get_customer_list(session : session_user ,authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    return service_customer.get_list()


@router.get("/{customer_id}")
def get_customer(customer_id: UUID, session : session_user ,authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    user: User = service_user.get_by_id(customer_id)
    if user is None:
        raise HTTPException(f"User with id {customer_id} not found")

    customer: Customer = service_customer.get_by_id(customer_id)
    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer with id {customer_id} not found"
        )


    schema_us = BaseUser(
        email=user.email,
        password=user.password,
        type_user=user.type_user
    )

    schema_cu = CustomerDB(
                        id= customer.id,
                        created_at= customer.created_at,
                        updated_at= customer.updated_at,
                        name_customer= customer.name_customer,
                        surname= customer.surname,
                        date_birth= customer.date_birth,
                        address_customer= customer.address_customer,
                        is_enabled = customer.is_enabled,
                        )
    user_data = schema_us.model_dump()
    customer_data = schema_cu.model_dump()
    combined_data = {**user_data, **customer_data}
    
    total_customer = TotalCustomerSchema(**combined_data)
    print(total_customer)

    return total_customer

@router.post("/{user_id}")
def create_customer(user_id: UUID, customer: NewCustomerSchema):
    #controllo che esiste l utente
    verify_user: User = service_user.get_by_id(user_id)
    if verify_user is None:
        raise ValueError("User not found")
    return service_customer.create(user_id,customer)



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


@router.delete("/{customer_id}")
def delete_customer(customer_id: UUID):
    return service_user.deactivate(customer_id)
