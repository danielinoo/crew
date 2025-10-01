from typing import Any, Optional, Protocol
from pydantic import BaseModel
from sqlalchemy import UUID
from sqlalchemy.orm import Session
from database.database_manager import db_manager
from schema.all_schemas import FilterInput
from schema.base_schema import BaseModel

#any--> qualsiasi tipo .. protocol --> funzione di typing avanzato per definire due interfacce strutturali

# interfaccia per i repository  Chi la implementa deve  fare i metodi definiti qui sotto
class RepositoryProtocol(Protocol):

    #Legge un insieme di dati con filtro/paginazione (tipo get_list).
    def read_by_options(self) -> Any: ...


    def get_by_id(self, id: UUID) -> Any: ...


    def create(self, schema: Any) -> Any: ...


    def update_attr(self, id: UUID, attr: str, value: Any) -> Any: ...


    def whole_update(self, session: Session, id: UUID, schema: Any) -> Any: ...


    def delete_by_id(self, id: UUID) -> Any: ...

    def get_all (self) -> Any: ...


    def deactivate(self, id: UUID): ...

    def filter_all(self, filters: FilterInput): ...
class BaseService:
    #collegamento repository
    def __init__(self, repository: RepositoryProtocol) -> None:
        self._repository = repository

    #richiede una lista di oggetti filtrati
    def get_list(self) -> Any:
        with db_manager.get_session() as session:
            return self._repository.get_all(session)
    

    def get_by_id(self, id: UUID) -> Any:
        with db_manager.get_session() as session:
            return self._repository.get_by_id(session,id)

    def add(self, schema: BaseModel) -> Any:
        with db_manager.get_session() as session:
            return self._repository.create(session,**schema.model_dump())

    #aggiorna un singolo campo
    def patch_attr(self, id: UUID, attr: str, value: Any) -> Any:      
        with db_manager.get_session() as session:
            return self._repository.update_attr(id, attr, value)

    def remove_by_id(self, id: UUID) -> Any:
        with db_manager.get_session() as session:
            return self._repository.delete_by_id(session,id) #controllare se funziona


    #aggiorna un oggetto intero
    def put_update(self, id: UUID, schema: BaseModel) -> Any:
        with db_manager.get_session() as session:
            return self._repository.update(session, id, **schema.model_dump())
        # **schema.model_dump(exclude={"id"})


    #chiude sessione
    def close_scoped_session(self):
        self._repository.close_scoped_session()

    def deactivate(self, id: UUID):
        with db_manager.get_session() as session:
            return self._repository.deactivate(session, id)       

    def filter_all(self,filters: FilterInput):
        with db_manager.get_session() as session:
            return self._repository.filter_all(session, column_sort = filters.column_sort, ascending = filters.order, columns_search = filters.column_search, text = filters.text)