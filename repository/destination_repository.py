from typing import Optional
from uuid import UUID
from models.destination import Destination
from repository.base_repository import T, BaseRepository
from sqlalchemy.orm import Session,joinedload
from sqlalchemy.exc import SQLAlchemyError

from schema.all_schemas import DestinationListPlaces, placeBase

class DestinationRepository(BaseRepository[Destination]):
    def __init__(self):
        super().__init__(Destination)

    def destination_listPlace(self, session: Session, destination_id: UUID):

        return session.query(Destination).join(Destination.places).options(joinedload(Destination.places)).filter(Destination.id == destination_id).first()

