from typing import Union

from fastapi import FastAPI
from dotenv import load_dotenv

from database import db_manager
load_dotenv()

app = FastAPI()
db_manager.initialize_connection("postgresql")
#come si scrive:
# @app.get("/path/{event.pathparam}")
# def nomefunc(par):
#   ecc
# @app.put("/")
#ecc.

@app.get("/")
def read_root():
    return {"hello world"}