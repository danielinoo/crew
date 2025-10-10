from typing import Optional
from sqlalchemy import asc, desc, func
import sqlalchemy
from sqlalchemy.orm import Session, joinedload, selectinload, load_only
from models.destination import Destination
from models.iti_des import ItiDes
from models.itinerary import Itinerary
from models.reservation import Reservation
from models.ship import Ship
from models.cruise import Cruise
from models.dep_arr import DepArr
from repository.base_repository import BaseRepository
from schema.all_schemas import StatData

class CruiseRepository(BaseRepository[Cruise]):
    def __init__(self):
        super().__init__(Cruise)

    def get_all_cruises_data(self, session: Session):
        records = session.query(self.model.id, self.model.name_cruise, self.model.date_start, 
                self.model.date_end, self.model.type_cruise, self.model.img_url, 
                self.model.is_enabled, Itinerary.id.label("itinerary_id"), Itinerary.name_itinerary, self.model.ship_id, Ship.id.label("ship_id"), Ship.name_ship, Ship.gradoconf , Ship.is_enabled.label("ship_is_enabled")
                ).join(Ship, self.model.ship_id == Ship.id
                ).join(Itinerary, self.model.itinerary_id == Itinerary.id
                ).all()
        
        return records

    def get_by_itinerary(self, session: Session, id):
        return session.query(self.model).filter(self.model.itinerary_id == id).first()

    def get_cruise_details(self, session: Session, cruise_id):
        cruise = ( 
            session.query(self.model)
            .options(
                selectinload(self.model.ship)
                    .load_only(Ship.id, Ship.name_ship, Ship.gradoconf),
                selectinload(self.model.itinerary)
                    .load_only(Itinerary.id, Itinerary.name_itinerary),
                selectinload(self.model.destination_associations).options(
                       joinedload(DepArr.destination)
                    ),
                load_only(self.model.id)
            )
            .filter(self.model.id == cruise_id)
            .first()
        )
        if not cruise:
            raise ValueError("Cruise not found.")
        return cruise
    
    def get_cruise_with_destination(self, session: Session, cruise_id):
        return session.query(self.model).options(
            joinedload(self.model.ship),
            joinedload(self.model.itinerary),
            joinedload(self.model.reservations),
            selectinload(self.model.destination_associations).joinedload(DepArr.destination)
        ).filter(self.model.id == cruise_id).first()
    
    def cruise_summary(self, session: Session):
        return (
            session.query(
                Cruise.name_cruise.label("cruise_name"),
                Itinerary.name_itinerary.label("itinerary_name"),
                Destination.continent.label("continent"),
                Ship.name_ship.label("ship_name")
            )
            .join(Itinerary, Cruise.itinerary_id == Itinerary.id)
            .join(ItiDes, ItiDes.itinerary_id == Itinerary.id)
            .join(Destination, Destination.id == ItiDes.destination_id)
            .join(Ship, Ship.id == Cruise.ship_id)
            .filter(Cruise.is_enabled == True)
                        #.distinct()se più destinazioni hanno lo stesso continente
            .all()
        )
    
    def add_img(self, session: Session, cruise_id, filename):
        cruise = self.get_by_id(session, cruise_id)
        if cruise:
            setattr(cruise, "img_url", filename)
            session.commit()
            session.refresh(cruise)
            return cruise
        
    def search_filtered_cruises(self, session: Session, name_itinerary=None, date_start=None, date_end=None, cruise_type=None, gradoconf=None):
        return session.query(self.model.id, self.model.name_cruise, self.model.date_start, 
            self.model.date_end, self.model.type_cruise, self.model.img_url, self.model.is_enabled,
            Itinerary.id.label("itinerary_id"), Itinerary.name_itinerary, self.model.ship_id, Ship.name_ship, Ship.gradoconf, Ship.is_enabled.label("ship_is_enabled") 
            ).join(Ship, self.model.ship_id == Ship.id
            ).join(Itinerary, self.model.itinerary_id == Itinerary.id
            ).where(
                (self.model.is_enabled == True),
                (Itinerary.name_itinerary == name_itinerary) if name_itinerary is not None else True,
                (sqlalchemy.and_(self.model.date_start >= date_start, self.model.date_end <= date_end)) if date_start is not None and date_end is not None else True,
                (self.model.type_cruise.in_(cruise_type)) if cruise_type is not None else True,
                (Ship.gradoconf.in_(gradoconf)) if gradoconf is not None else True
            ).all()
    
    def filter_all(
        self,
        session: Session,
        column_sort: Optional[str] = None,
        ascending: bool = True,
        columns_search: Optional[str] = None,
        text: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ):
        
        query = (
            session.query(self.model)
            .join(self.model.ship)       
            .join(self.model.itinerary)   
            .options(
                selectinload(self.model.ship),       
                selectinload(self.model.itinerary)   
            )
        )

        
        if columns_search and text is not None:
            if not hasattr(self.model, columns_search):
                raise ValueError(
                    f"Model {self.model.__name__} has no column '{columns_search}'"
                )
            column_attr = getattr(self.model, columns_search)
            search_pattern = f"%{text}%"
            query = query.filter(column_attr.ilike(search_pattern))

        
        if column_sort:
            if not hasattr(self.model, column_sort):
                raise ValueError(
                    f"Model {self.model.__name__} has no column '{column_sort}'"
                )
            sort_attr = getattr(self.model, column_sort)
            order_func = asc if ascending else desc
            query = query.order_by(order_func(sort_attr))

       
        query = query.offset(skip).limit(limit)

        return query.all()
    

        
    def get_stat(self, session: Session) -> StatData:
            count_reservations = session.query(func.count(Reservation.id)).scalar() or 0
            count_cruise = session.query(func.count(Cruise.id)).scalar() or 0
            count_destination = session.query(func.count(Destination.id)).scalar() or 0
            #scalar ---> restituisce None se non ci sono record
            return StatData(
                count_reservations=count_reservations,
                count_cruise=count_cruise,
                count_destination=count_destination
            )
