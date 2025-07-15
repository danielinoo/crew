from datetime import timedelta
from typing import List

from schema.auth_schema import SignInResponse

from crew.utility.exceptions import AuthError
from utility.security import create_access_token, get_password_hash, verify_password, ACCESS_TOKEN_EXPIRE_MINUTES
from models.user import User as UserModel
from repository.user_repository import UserRepository
from schema.auth_schema import Payload,SignIn, SignUp
from schema.user_schema import UserSchema
from service.base_service import BaseService
from utility.hash import get_rand_hash
from database.database_manager import db_manager



class AuthService(BaseService):

    def __init__(self):
        self.user_repository = UserRepository()
        super().__init__(self.user_repository)
        

    def sign_in(self,request : SignIn) -> SignInResponse:

        with db_manager.get_session() as session:

            print(f"dentro login {request.email__eq} , {request.password}")
            user: UserModel = self.user_repository.get_by_email(session,request.email__eq)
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
        user_token = get_rand_hash()
        user = UserSchema(**user_info.model_dump(exclude_none=True), is_active=True, is_superuser=False, user_token=user_token)
        user.password = get_password_hash(user_info.password)
        created_user = self.user_repository.create(user)
        delattr(created_user, "password")
        return created_user