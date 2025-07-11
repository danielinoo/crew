from contextlib import AbstractContextManager
from typing import Any, Callable, Type, TypeVar

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload   #per gestione sessione e caricare relazioni eager  

#joinedload  --> Usandolo SQLAlchemy prende le query carica tutto in un'unica query ottimizzata.


from crew.utility.exceptions import DuplicatedError, NotFoundError  
from models.base_model import BaseModel
from query_builder import dict_to_sqlalchemy_filter_options  #funzione che costruisce i filtriSQLAchemy da un dizionario

T = TypeVar("T", bound=BaseModel) #definisce tipo generico di basemodel


class BaseRepository:

    #session_factory: una funzione che restituisce un context manager per la sessione DB
    #model: il modello SQLAlchemy specifico da gestire (es. Users,Cruises,...)
    def __init__(self, session_factory: Callable[..., AbstractContextManager[Session]], model: Type[T]) -> None:
        self.session_factory = session_factory
        self.model = model

    #Legge più istanze del modello, applicando filtri, paginazione e ordinamento
    #schema prende il baseModel e restituisce un dizionario con le chiavi dei campi  "schema.dict(exclude_none=True)"--> così esclude i None
    def read_by_options(self, schema: T, eager: bool = False) -> dict:
        with self.session_factory() as session:
            schema_as_dict: dict = schema.dict()
            ordering: str = schema_as_dict.get("ordering","id")  #Ottiene la chiave di ordinamento (es. "email" o "password").
            
            #ordina i risultati
            order_query = (
                getattr(self.model, ordering[1:]).desc()
                if ordering.startswith("-")
                else getattr(self.model, ordering).asc()
            )

            #ottiene parametri di paginazione
            page = schema_as_dict.get("page", 1)
            page_size = schema_as_dict.get("page_size", 20)

            #costruisce i filtri
            filter_options = dict_to_sqlalchemy_filter_options(self.model, schema.dict(exclude_none=True))
            
            #query di base
            query = session.query(self.model)
            #Se richiesto, fa il preload delle relazioni 
            if eager:
                for eager in getattr(self.model, "eagers", []):
                    query = query.options(joinedload(getattr(self.model, eager)))
            
            #aggiunge filtri e ordinamento
            filtered_query = query.filter(filter_options)
            query = filtered_query.order_by(order_query)
            
            #applica paginazione o restituisce i risultati
            if page_size == "all":
                query = query.all()
            else:
                query = query.limit(page_size).offset((page - 1) * page_size).all()
            
            #conta i risultati per il frontend e ritorna i risultati e le informazioni di ricerca
            total_count = filtered_query.count() 
            return {
                "founds": query,
                "search_options": {
                    "page": page,
                    "page_size": page_size,
                    "ordering": ordering,
                    "total_count": total_count,
                },
            }

    def read_by_id(self, id: int, eager: bool = False):
        with self.session_factory() as session:
            query = session.query(self.model)  #query base
            
            #Eager loading delle relazioni
            if eager:
                for eager in getattr(self.model, "eagers", []):
                    query = query.options(joinedload(getattr(self.model, eager)))
            query = query.filter(self.model.id == id).first()
            #Se non trova manda NotFoundError oppure  ritorna il risultato
            if not query:
                raise NotFoundError(detail=f"not found id : {id}")
            return query

    def create(self, schema: T):
        with self.session_factory() as session:
            #Crea un'istanza del modello
            query = self.model(**schema.dict())
            try:
                session.add(query)
                session.commit()
                session.refresh(query)
            except IntegrityError as e:
                raise DuplicatedError(detail=str(e.orig))
            return query
        
    #aggiorna un singolo attributo
    def update_attr(self, id: int, column: str, value: Any):
        with self.session_factory() as session:
            session.query(self.model).filter(self.model.id == id).update({column: value})
            session.commit()
            return self.read_by_id(id)

    #Aggiorna tutti gli attributi del record
    #.update(schema.dict(exclude_none=True)) --> per applicare l aggiornamento solo sui campi non none
    def whole_update(self, id: int, schema: T):
        with self.session_factory() as session:
            session.query(self.model).filter(self.model.id == id).update(schema.dict())
            session.commit()
            return self.read_by_id(id)

    def delete_by_id(self, id: int):
        with self.session_factory() as session:
            query = session.query(self.model).filter(self.model.id == id).first()
            if not query:
                raise NotFoundError(detail=f"not found id : {id}")
            session.delete(query)
            session.commit()

    #chiude la sessione manualmente
    def close_scoped_session(self):
        with self.session_factory() as session:
            return session.close()