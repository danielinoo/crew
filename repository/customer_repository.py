
from typing import List, Optional

from sqlalchemy.orm import Session

from models.customer import Customer
from models.reservation import Reservation
from models.cruise import Cruise
from repository.base_repository  import BaseRepository


class CustomerRepository(BaseRepository[Customer]):

    def __init__(self):
        super().__init__(Customer) 
    

    #1 customer con dati di reservation
    def query_lite_res(self,session:  Session,input_id):
        #"select(User, Address).join(User.addresses).order_by(User.id, Address.id)"
        
        return session.query(Customer.id.label("customer_id"), Customer.name_customer,Reservation.id.label("reservation_id"),Reservation.num_places, Cruise.id.label("cruise_id")).join(Reservation,Customer.id == Reservation.customer_id).join(Cruise, Reservation.cruise_id == Cruise.id).filter(Customer.id == input_id).all()
