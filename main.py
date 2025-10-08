from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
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
ENVIRONMENT = os.getenv("ENVIRONMENT", "production").lower()
print(f"\n\n\n\n\n\n ENV TIPO : {ENVIRONMENT}\n\n\n")
if ENVIRONMENT == "production":
    allow_origins = ["*"]
else: 
    allow_origins = ["http://localhost:3000"]
print(f"\n\n\n\n\n\n allow origin TIPO : {allow_origins}\n\n\n\n\n")
app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins, # Modifica con gli URL consentiti
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="./storage"), name="images")

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content=jsonable_encoder({"detail": exc.errors(), "body": exc.body}),
    )

# Aggiungi router
app.include_router(main_routers)

@app.get("/")
def read_root():
    return {f"hello world"}
