from fastapi import FastAPI
from dotenv import load_dotenv
from database.database_types import DatabaseType
from database import db_manager
import os

env_path = os.getenv("CONFIG_PATH")
print(env_path)
load_dotenv(dotenv_path=env_path)

app = FastAPI()
#db_manager.create_tables()
db_manager.initialize_connection(DatabaseType.POSTGRESQL)
#print(db_manager.id)


@app.get("/")
def read_root():
    return {f"{env_path} hello world"}