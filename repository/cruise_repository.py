from sqlalchemy.orm import Session, joinedload, selectinload
from models.destination import Destination
from models.iti_des import ItiDes
from models.itinerary import Itinerary
from models.ship import Ship
from models.cruise import Cruise
from models.dep_arr import DepArr
from repository.base_repository import BaseRepository

class CruiseRepository(BaseRepository[Cruise]):
    def __init__(self):
        super().__init__(Cruise)

    def get_all_cruises_data(self, session: Session):
        records = session.query(self.model.id, self.model.name_cruise, self.model.date_start, 
                self.model.date_end, self.model.type_cruise, self.model.img_url, 
                self.model.is_enabled, Itinerary.name_itinerary, self.model.ship_id, Ship.id.label("ship_id"), Ship.name_ship, Ship.gradoconf 
                ).join(Ship, self.model.ship_id == Ship.id
                ).join(Itinerary, self.model.itinerary_id == Itinerary.id
                ).all()
        
        return records

    def get_by_itinerary(self, session: Session, id):
        return session.query(self.model).filter(self.model.itinerary_id == id).first()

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
        
    def search_filtered_cruises(self, session: Session, cruise_id, selected_name_itinerary, selected_date_start, selected_date_end, selected_cruise_type, selected_gradoconf):
        cruise = self.get_by_id(session, cruise_id)
        if cruise:
            return session.query(self.model.id, self.model.name_cruise, self.model.date_start, 
                self.model.date_end, self.model.type_cruise, self.model.img_url, 
                self.model.is_enabled, Itinerary.name_itinerary, self.model.ship_id, Ship.name_ship, Ship.gradoconf 
                ).join(Ship, self.model.ship_id == Ship.id
                ).join(Itinerary, self.model.itinerary_id == Itinerary.id
                ).where(
                    (cruise.is_enabled == True),
                    (Itinerary.name_itinerary == selected_name_itinerary) if selected_name_itinerary is not None else True(),
                    (cruise.date_start >= selected_date_start and cruise.date_end <= selected_date_end) if selected_date_start is not None and selected_date_end is not None else True(),
                    (cruise.type_cruise in selected_cruise_type) if selected_cruise_type is not None else True(),
                    (Ship.gradoconf in selected_gradoconf) if selected_gradoconf is not None else True()
                ).all()