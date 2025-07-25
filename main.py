from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from database.database_types import DatabaseType
from database.database_manager import db_manager
from routes.list_routes import main_routers
from utility.container import Container
import os

@asynccontextmanager
async def lifespan(app: FastAPI):
    env_path = os.getenv("CONFIG_PATH")
    if not env_path or not os.path.isfile(env_path):
        raise ValueError("Invalid config path!")
    load_dotenv(dotenv_path=env_path)
    #db_manager.create_tables()
    db_manager.initialize_connection(DatabaseType.POSTGRESQL)
    #print(db_manager.id)
    yield
    db_manager.__close()

# Crea container
container = Container()
container.wire(modules=[
    "routes.auth_route",
    "routes.user_route"  # metti i percorsi reali delle tue route qui
])

app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Modifica con gli URL consentiti
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Aggiungi router
app.include_router(main_routers)

@app.get("/")
def read_root():
    return {f"hello world"}
