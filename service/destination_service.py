from typing import List
from uuid import UUID
from fastapi import HTTPException
from shapely import Point
from models.destination import Destination
from repository.destination_repository import DestinationRepository
from schema.all_schemas import DestinationDetails, DestinationMapData, ItineraryLimitInfo, SearchDestinations, DestinationCreationSchema
from schema.all_schemas import SearchDestinations
from service.base_service import BaseService
from database.database_manager import db_manager
from geoalchemy2.shape import to_shape, from_shape

destination_repository = DestinationRepository()

class DestinationService(BaseService):

    def __init__(self): 
        self.destination_repository = destination_repository
        super().__init__(self.destination_repository)

    def search_destinations(self, filters: SearchDestinations) -> List[DestinationMapData]:
        with db_manager.get_session() as session:
            # Se non ci sono filtri
            if not filters.continent and not filters.type_destination:
                data = self.destination_repository.get_map_data(session)
            else:
                data = self.destination_repository.search_destinations(
                    session,
                    continent=filters.continent,
                    type_dest=filters.type_destination
                )
            if not data:
                return []
            mapped_destinations = []
            for destination in data:
                location = to_shape(destination.location) if destination.location else None
                mapped_destinations.append(
                    DestinationMapData(
                        id=destination.id,
                        name=destination.name_destination,
                        latitude=location.y if location else None,
                        longitude=location.x if location else None,
                        is_enabled=destination.is_enabled,
                        img_url=destination.img_url if destination.img_url else None,
                        itineraries=[
                            ItineraryLimitInfo(
                                id=iti.id,
                                name_itinerary=iti.name_itinerary
                            )
                            for iti in (destination.itineraries or [])
                        ],
                    )
                )
            return mapped_destinations

    def add_dest(self, schema: DestinationCreationSchema):
        with db_manager.get_session() as session:
            try: 
                point = from_shape(Point(schema.longitude, schema.latitude), srid=4326)
                result = self.destination_repository.create(session, name_destination=schema.name_destination, continent=schema.continent, location=point, type_destination=schema.type_destination)
                if result is None: raise TypeError
                return result
            except TypeError as e:
                raise HTTPException(status_code=422, detail=e)
            except Exception as e:
                raise HTTPException(status_code=500, detail=e)
            
    def add_img(self, destination_id: UUID, file_name):
        if not isinstance(file_name, str):
            raise TypeError
        with db_manager.get_session() as session:
            dest = self.destination_repository.get_by_id(session, destination_id)
            if not dest:
                raise HTTPException(status_code=422)
            try: 
                result = self.destination_repository.add_img(session,id= destination_id, img_url=file_name)
                if not isinstance(result, Destination):
                    raise HTTPException(status_code=422)
                return result
            except Exception as e:
                raise HTTPException(status_code=422)

    def get_map_data(self) -> List[DestinationMapData]:
        with db_manager.get_session() as session:
            data = self.destination_repository.get_map_data(session)
            if not data:
                return []
            list_destination = [
                DestinationMapData(
                    id=destination.id,
                    name=destination.name_destination,  
                    latitude=to_shape(destination.location).y,   #in db le coordinate sono i binario devono essere convertite
                    longitude=to_shape(destination.location).x,
                    is_enabled=destination.is_enabled,
                    img_url=destination.img_url if destination.img_url else None,
                    itineraries=[
                        ItineraryLimitInfo(id=iti.id, name_itinerary=iti.name_itinerary)
                        for iti in destination.itineraries
                    ]
                )
                for destination in data
            ]
            return list_destination
    
    def get_destination_details(self, destination_id: UUID):
        with db_manager.get_session() as session:
            try:
                destination = self.destination_repository.get_by_id(session, destination_id)
                if destination is None: raise TypeError
                return DestinationDetails.model_validate({
                    "id": destination.id,
                    "name_destination": destination.name_destination,
                    "continent": destination.continent,
                    "type_destination": destination.type_destination,
                    "is_enabled": destination.is_enabled,
                    "img_url": destination.img_url,
                    "itineraries": [{
                        "id": itinerary.id,
                        "name_itinerary": itinerary.name_itinerary,
                        "is_enabled": itinerary.is_enabled,
                        "created_at": itinerary.created_at,
                        "updated_at": itinerary.updated_at
                    } for itinerary in destination.itineraries],
                    "places": [{
                        "id": place.id,
                        "name_place": place.name_place,
                        "is_enabled": place.is_enabled,
                        "img_url": place.img_url
                    } for place in destination.places]
                })
            except TypeError as e:
                raise HTTPException(status_code=422, detail=e)
            except Exception as e:
                raise HTTPException(status_code=500, detail=e)