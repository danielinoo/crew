from datetime import timedelta
from typing import List

from schema.auth_schema import SignInResponse

from crew.utility.exceptions import AuthError
from utility.security import create_access_token, get_password_hash, verify_password, ACCESS_TOKEN_EXPIRE_MINUTES
from models.user import User
from repository.user_repository import UserRepository
from schema.auth_schema import Payload,SignIn, SignUp
from schema.user_schema import FindUser
from service.base_service import BaseService
from utility.hash import get_rand_hash
from database.database_manager import db_manager



class AuthService(BaseService):

    def __init__(self):
        self.user_repository = UserRepository()
        super().__init__(self.user_repository)
        

    def sign_in(self,request : SignIn) -> SignInResponse:

        with db_manager.get_session() as session:


            # find_user = FindUser()
            # find_user.email__eq = request.email__eq
            # user: User = self.user_repository.get_by_email(session,find_user.email__eq)
            # if user is None:
            #     raise AuthError("User not found")
            # # if not found_user.is_active:
            # #     raise AuthError(detail="Account is not active")
            # if not verify_password(sign_in_info.password, user.password):
            #     raise AuthError(detail="Incorrect email or password")
            # delattr(user, "password")
            # payload = Payload(
            #     id=user.id,
            #     email=user.email,
            #     # name=user.name,
            #     type_user = user.type_user,
            # )
            

            user = self.user_repository.get_by_email(session,request)
            # token_lifespan = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
            # access_token, expiration_datetime = create_access_token(payload.model_dump(), token_lifespan)
            
            print(f"\n\n\n\n\n USER DI SIGN IN {user.id, user.email, user.type_user}\n\n\n\n\n")
            
            
        sign_in_result = {
                "access_token": "blah blah",
                "expiration": 1000,
                "user_info": user,
            
            }


            # # return SignInResponse()
        return sign_in_result

    def registration(self, user_info: SignUp):
        user_token = get_rand_hash()
        user = User(**user_info.model_dump(exclude_none=True), is_active=True, is_superuser=False, user_token=user_token)
        user.password = get_password_hash(user_info.password)
        created_user = self.user_repository.create(user)
        delattr(created_user, "password")
        return created_user