from sqlalchemy.orm import Session, joinedload, selectinload
from models.cruise import Cruise
from models.dep_arr import DepArr
from repository.base_repository import T, BaseRepository

class CruiseRepository(BaseRepository[Cruise]):
    def __init__(self):
        super().__init__(Cruise)

    def get_by_itinerary(self, session: Session, id):
        return session.query(self.model).filter(self.model.itinerary_id == id).first()

    def get_cruise_with_destination(self, session: Session, cruise_id):
        return session.query(self.model).options(
            joinedload(self.model.ship),
            joinedload(self.model.itinerary),
            joinedload(self.model.reservations),
            selectinload(self.model.destination_associations).joinedload(DepArr.destination)
        ).filter(self.model.id == cruise_id).first()