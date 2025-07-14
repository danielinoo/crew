from contextlib import asynccontextmanager
from fastapi import FastAPI
from dotenv import load_dotenv
from database.database_types import DatabaseType
from database import db_manager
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

app = FastAPI(lifespan=lifespan)

@app.get("/")
def read_root():
    return {f"hello world"}