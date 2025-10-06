from fastapi import APIRouter, Response, Request
from fastapi.responses import JSONResponse
from service.customer_service import CustomerService
from utility.dependencies import session_user
from schema.auth_schema import SignIn, SignInResponse, SignUp
from schema.all_schemas  import UserInfo, UserSchema
from service.auth_service import AuthService
import os
router = APIRouter(prefix="/auth",tags=["auth"],
)
ENVIRONMENT = os.getenv("ENVIRONMENT", "production").lower()
IS_PRODUCTION = ENVIRONMENT == "production"

auth_service = AuthService()
customer_service = CustomerService()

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


@router.post("/sign-up", response_model=UserInfo)
def sign_up(user_info: SignUp):
    try:
        print(user_info.date_birth)
        user = auth_service.registration(user_info.email, user_info.password, user_info.type_user)
        if user is None: raise TypeError
        customer = customer_service.create(user.id, user_info.name_customer, user_info.surname, user_info.date_birth, user_info.address_customer)
        if customer is None: raise TypeError
        return user
    except Exception as expt:
        print("Error:", str(expt))
        raise expt

@router.get("/me")
async def get_me(session: session_user) -> UserSchema:
    return session

@router.post("/logout")
async def logout(request: Request):
    response = JSONResponse(content={"detail": "Logged out"})
    response.delete_cookie("session")
    return response
