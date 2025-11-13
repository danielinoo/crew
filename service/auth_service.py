from fastapi import HTTPException
from pydantic import ValidationError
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
        super().__init__(self.user_repository)
        
    def sign_in(self, request: SignIn):
        with db_manager.get_session() as session:
            try: 
                user: User = self.user_repository.get_by_email(session,request.email__eq)
                if user is None or not verify_password(request.password, user.password) or not user.is_enabled:
                    raise AuthError(detail="Invalid user")
                return UserSchema.model_validate({
                    "id": user.id,
                    "email": user.email,
                    "type_user": user.type_user,
                })
            except ValidationError:
                raise HTTPException(status_code=422)
            except AuthError as e:
                raise HTTPException(status_code=401, detail=e)
            
    def registration(self, email, password, type_user):
        with db_manager.get_session() as session:
            try:
                user = self.user_repository.get_by_email(session, email)
                if user:
                    raise Conflict("Email already in use")
                hash_password = get_password_hash(password)
                if not hash_password: raise TypeError
                created_user = self.user_repository.create(session, email=email, password=hash_password, type_user=type_user)
                if created_user is None: raise TypeError
                return UserInfo.model_validate({
                    "id": created_user.id,
                    "email": created_user.email,
                    "type_user": created_user.type_user,
                    "is_enabled": created_user.is_enabled
                })
            except Conflict:
                raise HTTPException(status_code=409)
            except (TypeError, ValidationError) as e:
                raise HTTPException(status_code=422, detail=e)
            except Exception as e:
                raise HTTPException(status_code=500)