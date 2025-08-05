from datetime import datetime
from sqlalchemy.orm import Session
from models.cab_res import CabRes
from models.cruise import Cruise
from models.reservation import Reservation
from repository.base_repository import BaseRepository
from sqlalchemy.exc import SQLAlchemyError

class ReservationRepository(BaseRepository[Reservation]):
    def __init__(self):
        super().__init__(Reservation)

    def get_customer_reservations(self, session: Session, customer_id):
        records = session.query(self.model.id, Cruise, CabRes.price, self.model.cancelled, self.model.is_enabled).join(
            Cruise, self.model.cruise_id == Cruise.id
        ).join(
            CabRes, self.model.id == CabRes.reservation_id
        ).filter(
            self.model.customer_id == customer_id
        ).all()
        print(f"CUSTOMER RESERVATION QUERY: {records}")
        return records
    

    def cancel_reservation(self, session: Session, reservation_id):
        try:
            db_obj = self.get_by_id(session, reservation_id)
            if db_obj:
                setattr(db_obj, "cancelled", True)
                setattr(db_obj, "cancelled_at", datetime.now())
                session.commit()
                session.refresh(db_obj)
            return db_obj
        except SQLAlchemyError as e:
            session.rollback()
            raise e