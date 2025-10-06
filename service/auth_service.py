from datetime import timedelta
from fastapi import HTTPException
from pydantic import ValidationError
from repository.customer_repository import CustomerRepository
from schema.auth_schema import SignInResponse
from utility.exceptions import AuthError, Conflict
from utility.security import create_access_token, get_password_hash, verify_password, ACCESS_TOKEN_EXPIRE_MINUTES
from models.user import User
from repository.user_repository import UserRepository
from schema.auth_schema import Payload,SignIn
from schema.all_schemas import UserInfo, UserSchema
from service.base_service import BaseService
from database.database_manager import db_manager

class AuthService(BaseService):

    def __init__(self):
        self.user_repository = UserRepository()
        self.customer_repository = CustomerRepository()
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
            user_schema = UserSchema(
                id=user.id,
                email=user.email,
                password=request.password,
                type_user=user.type_user,
            )
            token_lifespan = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
            access_token, expiration_datetime = create_access_token(payload.model_dump(), token_lifespan)
            signin_result = SignInResponse(
                                access_token=access_token,
                                expiration=expiration_datetime,
                                user_info=user_schema
                            )

            return signin_result

    def registration(self, email, password, type_user):
        with db_manager.get_session() as session:
            try:
                user = self.user_repository.get_by_email(session, email)
                if user:
                    raise Conflict("Email already in use")
                hash_password = get_password_hash(password)
                created_user = self.user_repository.create(session, email=email, password=hash_password, type_user=type_user)
                if created_user is None: raise TypeError
                print("\n\n\n\n CREATED USER", created_user)
                return UserInfo.model_validate({
                    "id": created_user.id,
                    "email": created_user.email,
                    "type_user": created_user.type_user,
                    "is_enabled": created_user.is_enabled
                })
            except ValidationError as e:
                print(e) 
                raise HTTPException(status_code=422)
            except Exception as e:
                print(e)