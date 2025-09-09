from sqlalchemy.orm import Session
from models.cabins import Cabin
from repository.base_repository import BaseRepository

class CabinRepository(BaseRepository[Cabin]):
    def __init__(self):
        super().__init__(Cabin)

    def check_unique_constr(self, session: Session, ship_id, num_cabin):
        return session.query(self.model).filter(self.model.num == num_cabin, self.model.ship_id == ship_id).first()
    
    def list_cabin(self, session: Session, ship_id):
        return session.query(self.model).filter(self.model.ship_id == ship_id).all()
        