from dependency_injector.wiring import Provide, inject
from fastapi import Depends
from jose import jwt,JWTError

from pydantic import ValidationError

from database.database_manager import SECRET_KEY
from utility.container import Container


from utility.exceptions import AuthError
from utility.security import ALGORITHM, JWTBearer
from models.user import User
from schema.auth_schema import Payload
from service.user_service import UserService


@inject
def get_current_user(token: str = Depends(JWTBearer()),
                    service: UserService = Depends(Provide[Container.user_service]),
) -> User:
    try:
        payload = jwt.decode(token,SECRET_KEY, algorithms=ALGORITHM)
        token_data = Payload(**payload)
    except (JWTError, ValidationError):
        raise AuthError(detail="Could not validate credentials")
    current_user: User = service.get_by_id(token_data.id)
    if not current_user:
        raise AuthError(detail="User not found")
    return current_user



