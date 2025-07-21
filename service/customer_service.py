from uuid import UUID
from models.user import User
from models.customer import Customer
from repository.customer_repository import CustomerRepository
from service.base_service import BaseService
from database.database_manager import db_manager
from schema.customer_schema import NewCustomerSchema, CustomerDB

from service.user_service import UserService

user_repository = UserService()

class CustomerService(BaseService):

    def __init__(self): 
        self.customer_repository = CustomerRepository()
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
               
               raise ValueError(f"Error in customer creation{e}")
            
           
            Complete_customer = self.customer_repository.create(session,**customer.model_dump())

           
            return Complete_customer
