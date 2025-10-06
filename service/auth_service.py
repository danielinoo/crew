from fastapi import HTTPException
from pydantic import ValidationError
from repository.customer_repository import CustomerRepository
from schema.auth_schema import SignInResponse
from utility.exceptions import AuthError, Conflict
from utility.security import get_password_hash, verify_password
from models.user import User
from repository.user_repository import UserRepository
from schema.auth_schema import SignIn
from schema.all_schemas import UserInfo, UserSchema
from service.base_service import BaseService
from database.database_manager import db_manager

class AuthService(BaseService):

    def __init__(self):
        self.user_repository = UserRepository()
        self.customer_repository = CustomerRepository()
        super().__init__(self.user_repository)
        
    def sign_in(self,request: SignIn) -> SignInResponse:
        with db_manager.get_session() as session:
            try: 
                print(f"dentro login {request.email__eq} , {request.password}")
                user: User = self.user_repository.get_by_email(session,request.email__eq)
                if user is None or not verify_password(request.password, user.password) or not user.is_enabled:
                    raise AuthError(detail="Incorrect email or password")
                delattr(user, "password")
                user_schema = UserSchema(
                    id=user.id,
                    email=user.email,
                    type_user=user.type_user,
                )
                return user_schema
            except AuthError as e:
                raise e
            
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