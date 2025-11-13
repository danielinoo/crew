from datetime import timedelta
from fastapi import APIRouter, Response, Request
from fastapi.responses import JSONResponse
from service.customer_service import CustomerService
from utility.dependencies import session_user
from schema.auth_schema import SignIn, SignInResponse, SignUp
from schema.all_schemas  import UserInfo, UserSchema
from service.auth_service import AuthService
import os
from utility.security import ACCESS_TOKEN_EXPIRE_MINUTES, create_access_token

router = APIRouter(prefix="/auth", tags=["auth"])

ENVIRONMENT = os.getenv("ENVIRONMENT", "production").lower()
IS_PRODUCTION = ENVIRONMENT == "production"

auth_service = AuthService()
customer_service = CustomerService()

@router.post("/sign-in", response_model=SignInResponse)
def sign_in(request: SignIn, response: Response) -> SignInResponse:
    try:
        user: UserSchema = auth_service.sign_in(request)
        if user is None or not isinstance(user, UserSchema): raise TypeError
        token_lifespan = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token, expiration_datetime = create_access_token(user.model_dump(mode="json"), token_lifespan)
        response.set_cookie(
            key="session", 
            value=access_token, 
            max_age=expiration_datetime, 
            expires=expiration_datetime, 
            httponly=True, 
            secure=IS_PRODUCTION,                         
            samesite="none" if IS_PRODUCTION else "lax" 
        )
        result = SignInResponse(user_info=user)
        return result
    except TypeError:
        raise TypeError
    except Exception:
        raise Exception
    
@router.post("/sign-up", response_model=UserInfo)
def sign_up(user_info: SignUp):
    try:
        user = auth_service.registration(user_info.email, user_info.password, user_info.type_user)
        if user is None: raise TypeError
        customer_service.create(user.id, user_info.name_customer, user_info.surname, user_info.date_birth, user_info.address_customer)
        return user
    except TypeError:
        raise TypeError

@router.get("/me")
async def get_me(session: session_user) -> UserSchema:
    return session

@router.post("/logout")
async def logout(session: session_user, request: Request):
    response = JSONResponse(content={"detail": "Logged out"})
    response.delete_cookie("session")
    return response