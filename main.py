from fastapi import FastAPI
from dotenv import load_dotenv
from database.database_types import DatabaseType
from database import db_manager
from pathlib import Path

env_path = Path("$HOME/./crew/.env")
load_dotenv(dotenv_path=env_path)

app = FastAPI()
#db_manager.create_tables()
db_manager.initialize_connection(DatabaseType.POSTGRESQL)
db_manager.counter += 1
print(db_manager.counter)
"""db_manager.initialize_connection(DatabaseType.POSTGRESQL)
db_manager.counter += 1
print(db_manager.counter)
db_manager.initialize_connection(DatabaseType.POSTGRESQL)
db_manager.counter += 1
print(db_manager.counter)"""
#come si scrive:
# @app.get("/path/{event.pathparam}")
# def nomefunc(par):
#   ecc
# @app.put("/")
#ecc.

@app.get("/")
def read_root():
    return {"hello world"}