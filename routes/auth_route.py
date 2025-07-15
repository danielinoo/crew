from dependency_injector.wiring import Provide  #Provide: serve per indicare quale dipendenza (es. un service) dev'essere iniettata automaticamente
from fastapi import APIRouter, Depends, Response #apirouter serve per creare un gruppo di endpoint , Depends serve per gestire dipendenze

from utility.middleware import inject
from utility.dependencies import get_current_user
from utility.container import Container
from schema.auth_schema import SignIn, SignInResponse, SignUp
from schema.user_schema import UserSchema
from service.auth_service import AuthService

router = APIRouter(prefix="/auth",tags=["auth"],
)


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
        secure=True, 
        samesite="Strict"
    )
    
    return result


@router.post("/sign-up", response_model=UserSchema)

def sign_up(user_info: SignUp, service: AuthService =  Depends(Provide[Container.auth_service])):
    return service.sign_up(user_info)


# @router.get("/me", response_model=User)
# @inject
# def get_me(current_user: User = Depends(Provide[Container.user_service])):
#     return get_current_user(current_user)