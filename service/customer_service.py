import json
from uuid import UUID
from models.customer import Customer
from models.user import User
from repository.customer_repository import CustomerRepository
from repository.reservation_repository import ReservationRepository
from repository.user_repository import UserRepository
from service.base_service import BaseService
from database.database_manager import db_manager
from schema.all_schemas import AllReservationInfo, CustomerReservationInfo, NewCustomerSchema, CustomerDB, TotalCustomerSchema

from service.user_service import UserService
from utility.exceptions import NotFoundError

user_repository = UserService()

class CustomerService(BaseService):

  def __init__(self): 
      self.customer_repository = CustomerRepository()
      self.reservation_repository = ReservationRepository()
      self.user_repository = UserRepository()
      super().__init__(self.customer_repository)
  
  def create(self,user_id : UUID,NewCustomer : NewCustomerSchema):
      with db_manager.get_session() as session:
          try:
            customer : CustomerDB= CustomerDB (
              id = user_id,
              name_customer= NewCustomer.name_customer,
              surname = NewCustomer.surname,
              date_birth= NewCustomer.date_birth,
              address_customer= NewCustomer.address_customer,

            )
          except Exception as e:
              
              raise ValueError(f"Error in customer creation {e}")
          
          
          Complete_customer = self.customer_repository.create(session,**customer.model_dump())

          
          return Complete_customer
      
  def query_lite_res(self,id : UUID):
    with db_manager.get_session() as session:
        try:
          customer : Customer = self.customer_repository.get_by_id(session,id)
        except Exception as e:
            raise ValueError(f"Customer not found {e}")
        
        result = self.customer_repository.query_lite_res(session,id)
        return result
      
  def get_reservations_list(self, customer_id: UUID):
    with db_manager.get_session() as session:
      try:
        reservation_list = self.reservation_repository.get_customer_reservations(session, customer_id)
        distinct_reservations = []
        for elem in reservation_list:
          found = False
          status = "Active"
          if elem[3] == True:
            status = "Cancelled"
          for res in distinct_reservations:
            if elem[0] == res[0]:
                res[2] += elem[2]
                found = True
                break
          if not found:
            distinct_reservations.append([elem[0], elem[1], elem[2], status])
        return [AllReservationInfo.model_validate({'id': res_id, 'cruise': cruise,  'price': price, 'status': status}, from_attributes=True) for res_id, cruise, price, status in distinct_reservations]
      except Exception as e:
        raise ValueError(f"{e}")    

  def get_customer_details(self, customer_id: UUID):
    with db_manager.get_session() as session:
      user = self.user_repository.get_by_id(session, customer_id)
      if not user:
        raise NotFoundError("User not found")
      if not isinstance(user, User):
        raise TypeError("Invalid response")
      customer = self.customer_repository.get_by_id(session, customer_id)
      if not customer:
        raise NotFoundError("Customer not found")
      if not isinstance(customer, Customer):
        raise TypeError("Invalid response")
      return TotalCustomerSchema.model_validate({
        "id": user.id,
        "email": user.email,
        "type_user": user.type_user,
        "name_customer": customer.name_customer,
        "surname": customer.surname,
        "date_birth": customer.date_birth,
        "address_customer": customer.address_customer,
        "is_enabled": customer.is_enabled
      })