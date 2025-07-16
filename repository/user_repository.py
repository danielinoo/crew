
from typing import List, Optional
from sqlalchemy.orm import Session

from models.user import User
from repository.base_repository  import BaseRepository


class UserRepository(BaseRepository[User]):
    #prova
    def __init__(self):
        super().__init__(User) 

    def get_by_email(self, session: Session, email: str) -> Optional[User]:
        return session.query(self.model).filter(self.model.email == email).first()
    
