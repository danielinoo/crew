from typing import Union

from fastapi import FastAPI

app = FastAPI()

#come si scrive:
# @app.get("/path/{event.pathparam}")
# def nomefunc(par):
#   ecc
# @app.put("/")
#ecc.

@app.get("/")
def read_root():
    return {"hello world"}