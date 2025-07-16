from typing import Any, Protocol
from sqlalchemy import UUID

#any--> qualsiasi tipo .. protocol --> funzione di typing avanzato per definire due interfacce strutturali

# interfaccia per i repository  Chi la implementa deve  fare i metodi definiti qui sotto
class RepositoryProtocol(Protocol):

    #Legge un insieme di dati con filtro/paginazione (tipo get_list).
    def read_by_options(self, schema: Any) -> Any: ...


    def read_by_id(self, id: int) -> Any: ...


    def create(self, schema: Any) -> Any: ...


    def update_attr(self, id: int, attr: str, value: Any) -> Any: ...


    def whole_update(self, id: int, schema: Any) -> Any: ...


    def delete_by_id(self, id: int) -> Any: ...


class BaseService:
    #collegamento repository
    def __init__(self, repository: RepositoryProtocol) -> None:
        self._repository = repository

    #richiede una lista di oggetti filtrati
    def get_list(self, schema: Any) -> Any:
        return self._repository.read_by_options(schema)

    def get_by_id(self, user_id: int) -> Any:
        return self._repository.read_by_id(user_id)

    def add(self, schema: Any) -> Any:
        return self._repository.create(schema)

    #aggiorna un singolo campo
    def patch_attr(self, id: int, attr: str, value: Any) -> Any:
        return self._repository.update_attr(id, attr, value)

    #aggiorna un oggetto intero
    def put_update(self, id: int, schema: Any) -> Any:
        return self._repository.whole_update(id, schema)

    def remove_by_id(self, id: int) -> Any:
        return self._repository.delete_by_id(id)

    #chiude sessione
    def close_scoped_session(self):
        self._repository.close_scoped_session()