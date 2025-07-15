# from fastapi import FastAPI
# from dotenv import load_dotenv
# from database.database_types import DatabaseType
# from database.database_manager import db_manager
# from routes.list_routes import main_routers # importa il router principale
# from utility.container import Container
# import os


# env_path = os.getenv("CONFIG_PATH")
# load_dotenv(dotenv_path=env_path)


 
# app = FastAPI()
# #db_manager.create_tables()
# db_manager.initialize_connection(DatabaseType.POSTGRESQL)




# #prende la lista di routes
# app.include_router(main_routers) 

# @app.get("/")
# def read_root():
#     return {"hello world"}




from fastapi import FastAPI
from dotenv import load_dotenv
from database.database_types import DatabaseType
from database.database_manager import db_manager
from routes.list_routes import main_routers
from utility.container import Container
import os

env_path = os.getenv("CONFIG_PATH")
load_dotenv(dotenv_path=env_path)


from models.cabins import Cabin
from models.ship import Ship



# Crea container
container = Container()
container.wire(modules=[
    "routes.auth_route",
    "routes.user_route"  # metti i percorsi reali delle tue route qui
])

app = FastAPI()
#db_manager.create_tables()
db_manager.initialize_connection(DatabaseType.POSTGRESQL)



# Aggiungi router
app.include_router(main_routers)

@app.get("/")
def read_root():
    return {"hello world"}
