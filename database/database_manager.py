from contextlib import contextmanager
import os
from sqlalchemy import create_engine 
from sqlalchemy.orm import declarative_base, sessionmaker
from uuid import uuid4
from database.database_types import DatabaseType
from models.base_model import Base




from sqlalchemy.orm import configure_mappers
import models.ship
import models.itinerary
import models.cruise
import models.user
import models.customer
import models.cabins
import models.reservation
import models.cab_res
import models.destination
import models.iti_des
import models.dep_arr
import models.place
SECRET_KEY: str = os.getenv("SECRET_KEY", "")
class DatabaseManager:

    def __init__(self):
        self.engine = None
        self.SessionLocal = None
        self.Base = Base
        self.id = uuid4()

    #funzione per generare URL di connessione (i parametri necessari li ricavo direttamente da .env)
    def __create_url(self, db_type:DatabaseType) -> str:
        #print("Create url")
        #if postgres
        # postgresql://{user}:{password}@{host}:{port}/{database}"
        if db_type == DatabaseType.POSTGRESQL:
            user = os.getenv('DB_USER')
            password = os.getenv('DB_PASSWORD')
            host = os.getenv('DB_HOST')
            port = os.getenv('DB_PORT')
            database = os.getenv('DB_NAME')
            print(f'postgresql://{user}:{password}@{host}:{port}/{database}')
            return f'postgresql://{user}:{password}@{host}:{port}/{database}'

        #if MYSQL
        # mysql+pymysql://{user}:{password}@{host}:{port}/{database}
        elif db_type == DatabaseType.MYSQL:
            user = os.getenv('DB_USER')
            password = os.getenv('DB_PASSWORD')
            host = os.getenv('DB_HOST')
            port = os.getenv('DB_PORT')
            database = os.getenv('DB_NAME')
            return f'mysql+pymsql://{user}:{password}@{host}:{port}/{database}'

        else:
            raise ValueError(f"Unsupported database type: {db_type}") 
        

    #funct per inizializzare connessione
    def initialize_connection(self, db_type:DatabaseType):
        #prende URL
        #print("Initialize connection")
        url = self.__create_url(db_type)


        #configurazione dell'engine
        # engine_kwargs = {
        #     'echo' : os.getenv('DB_ECHO', False),
        #     'pool_pre_ping': True
        # }

        #prova seconda versione
        engine_kwargs = {
        'echo':True, #os.getenv('DB_ECHO', '').lower() in ('true', '1', 'yes'),
        'pool_pre_ping': True
}





        #creazione engine e sessione
        try: 
            self.engine = create_engine(url, **engine_kwargs)
            self.Base.metadata.bind = self.engine
            self.engine.connect()
            self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)



        except Exception as e:
            print(f"Engine creation error: {e}")

    def create_tables(self):

        configure_mappers() #forzo sqlAlchemy a registrare tutti i mapper

        self.Base.metadata.create_all(bind=self.engine)
        #in metadata sono definite gli schemi delle tabelle; usa il database engine scelto. se non esistono già queste tabelle, le crea

    #richiamata in UserService   
    @contextmanager
    def get_session(self):
   
        session = self.SessionLocal()
        try:
            yield session
            # session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    #__close database connection
    def close(self):
        if self.engine:
            self.engine.dispose()

# Global database manager instance
db_manager = DatabaseManager()