from datetime import timedelta
from typing import List

from schema.auth_schema import SignInResponse

from utility.exceptions import AuthError, Conflict
from utility.security import create_access_token, get_password_hash, verify_password, ACCESS_TOKEN_EXPIRE_MINUTES
from models.user import User
from repository.user_repository import UserRepository
from schema.auth_schema import Payload,SignIn, SignUp
from schema.all_schemas import UserSchema
from service.base_service import BaseService
from database.database_manager import db_manager



class AuthService(BaseService):

    def __init__(self):
        self.user_repository = UserRepository()
        super().__init__(self.user_repository)
        

    def sign_in(self,request : SignIn) -> SignInResponse:

        with db_manager.get_session() as session:

            print(f"dentro login {request.email__eq} , {request.password}")
            user: User = self.user_repository.get_by_email(session,request.email__eq)
            if user is None or not verify_password(request.password, user.password):
               raise AuthError(detail="Incorrect email or password")

            delattr(user, "password")
            payload = Payload(
                id=str(user.id),
                email=user.email,
                type_user = user.type_user,
            )
            

            # Convert user model to user schema
            user_schema = UserSchema(
                id=user.id,
                email=user.email,
                password=request.password,
                type_user=user.type_user,
            )

            token_lifespan = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
            access_token, expiration_datetime = create_access_token(payload.model_dump(), token_lifespan)
            
            print(f"CHECK DATA TO STORE: {access_token} , {expiration_datetime}, {payload.model_dump()}")
   
            print(f"")
            signin_result = SignInResponse(
                                access_token=access_token,
                                expiration=expiration_datetime,
                                user_info=user_schema
                            )

            return signin_result

    def registration(self, user_info: SignUp):
    
        with db_manager.get_session() as session:
            user = self.user_repository.get_by_email(session, user_info.email)
            if user:
                raise Conflict("Email already in use")
            hash_password = get_password_hash(user_info.password)

            #creazione userSchema (manca id)
            # user = UserSchema(**user_info.model_dump())
            created_user = self.user_repository.create(
                session,
                email=user_info.email,
                password=hash_password,
                type_user=user_info.type_user)
            delattr(created_user, "password")
            user_schema = UserSchema(
                id=created_user.id,
                email=created_user.email,
                type_user=created_user.type_user,
                )
            return user_schema