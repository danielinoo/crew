from datetime import datetime
from uuid import UUID
from sqlalchemy import and_, exists, select
from sqlalchemy.orm import Session, load_only, selectinload
from models.cab_res import CabRes
from models.cabins import Cabin
from models.cruise import Cruise
from models.reservation import Reservation
from repository.base_repository import BaseRepository
from sqlalchemy.exc import SQLAlchemyError

class CabinRepository(BaseRepository[Cabin]):
    def __init__(self):
        super().__init__(Cabin)

    def check_unique_constr(self, session: Session, ship_id, num_cabin):
        return session.query(self.model).filter(self.model.num == num_cabin, self.model.ship_id == ship_id).first()
    
    def list_cabin(self, session: Session, ship_id):
        return session.query(self.model).filter(self.model.ship_id == ship_id).all()
        
    def create(self, session: Session, num: str, ship_id: UUID, type_cabin: str, num_places: int, price: float):
        now = datetime.now()
        try:
            cruises = (session.query(Cruise).options(
                load_only(Cruise.id, Cruise.created_at, Cruise.date_start, Cruise.tot_cabins)
            ).filter(Cruise.ship_id == ship_id)).all()
            for cruise in cruises:
                if cruise.created_at < now and now < cruise.date_start:
                    setattr(cruise, "tot_cabins", cruise.tot_cabins+1)  
            db_obj = self.model(num=num, ship_id=ship_id, type_cabin=type_cabin, num_places=num_places, price=price)
            session.add(db_obj)
            session.commit()
            session.refresh(db_obj)
            return db_obj
        except SQLAlchemyError as e:
            session.rollback()
            raise e    
        
    def deactivate(self, session: Session, cabin_id: UUID, ship_id: UUID):
        now = datetime.now()
        cruises = (session.query(Cruise).options(
            load_only(Cruise.id, Cruise.created_at, Cruise.date_start, Cruise.tot_cabins)
        ).filter(Cruise.ship_id == ship_id)).all()
        
        def check_availability(cruise_id):
            return session.scalar(select(exists().where(
                and_(
                    CabRes.cabin_id == cabin_id,
                    CabRes.is_enabled == True,
                    Reservation.cruise_id == cruise_id,
                    CabRes.reservation_id == Reservation.id
                )
            )))
        
        for cruise in cruises:
            if cruise.created_at < now and now < cruise.date_start and not check_availability(cruise.id):
                setattr(cruise, "tot_cabins", cruise.tot_cabins-1)
        db_obj = self.get_by_id(session, cabin_id)
        if db_obj:
            setattr(db_obj, "is_enabled", False)
            session.commit()
            session.refresh(db_obj)
        return db_obj