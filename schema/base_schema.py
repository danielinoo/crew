from datetime import datetime,timezone
from typing import List, Optional, Union

from pydantic import BaseModel, Field
from uuid import UUID

class ModelBaseInfo(BaseModel):

    id: UUID

    #modifica
    created_at : datetime = Field(default_factory=datetime.now)
    updated_at  : datetime = Field(default_factory=datetime.now)

#usata per definire parametri di ricerca/paginazione
class FindBase(BaseModel):
    ordering: Optional[str]
    page: Optional[int]
    page_size: Optional[Union[int, str]]

# estende FindBase per includere anche il numero totale di risultati trovati
class SearchOptions(FindBase):
    total_count: Optional[int]

#rappresenta la risposta di una ricerca.
class FindResult(BaseModel):
    founds: Optional[List]
    search_options: Optional[SearchOptions]

#permette di filtrare una ricerca per intervallo di date sulla creazione (created_at)
class FindDateRange(BaseModel):
    created_at__lt: str
    created_at__lte: str
    created_at__gt: str
    created_at__gte: str

#Modello vuoto da usare quando non serve input
class Blank(BaseModel):
    pass