
from typing import List, Optional
from sqlalchemy.orm import Session

from models.customer import Customer
from repository.base_repository  import BaseRepository


class CustomerRepository(BaseRepository[Customer]):

    def __init__(self):
        super().__init__(Customer) 
