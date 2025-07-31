from dependency_injector.wiring import Provide  #Provide: serve per indicare quale dipendenza (es. un service) dev'essere iniettata automaticamente
from fastapi import APIRouter, Depends, Response, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse #apirouter serve per creare un gruppo di endpoint , Depends serve per gestire dipendenze

from utility.middleware import inject
from utility.dependencies import session_user
from utility.container import Container
from schema.auth_schema import SignIn, SignInResponse, SignUp
from schema.all_schemas  import UserSchema
from service.auth_service import AuthService
import os
router = APIRouter(prefix="/auth",tags=["auth"],
)
ENVIRONMENT = os.getenv("ENVIRONMENT", "production").lower()
IS_PRODUCTION = ENVIRONMENT == "production"

auth_service = AuthService()

# response_model=SignInResponse
@router.post("/sign-in", response_model=SignInResponse)
def sign_in(request: SignIn, response: Response) -> SignInResponse:
    result  : SignInResponse = auth_service.sign_in(request)

    response.set_cookie(
        key="session", 
        value=result.access_token, 
        max_age=result.expiration, 
        expires=result.expiration, 
        httponly=True, 
        secure=IS_PRODUCTION,                         
        samesite="none" if IS_PRODUCTION else "lax" 
    )
    
    return result


@router.post("/sign-up", response_model=UserSchema)
def sign_up(user_info: SignUp):
    user = auth_service.registration(user_info)
    response = JSONResponse(content=jsonable_encoder(user), status_code=201)
    return response


@router.get("/me")
async def get_me(session: session_user ) -> UserSchema:
    return session


@router.post("/logout")
async def logout(request: Request):
    response = JSONResponse(content={"detail": "Logged out"})
    response.delete_cookie("session")
    return response
