from typing import Annotated, List
from uuid import UUID
from fastapi import APIRouter, Depends
from utility.exceptions import NotFoundError
from utility.security import get_password_hash
from service.user_service import UserService
from utility.dependencies import is_user_authorized, session_user
from schema.all_schemas import BaseUser, CountUser, FilterUser, UserDetails, UserInfo, UserSchema

router = APIRouter(prefix="/users", tags=["users"])

service = UserService()

@router.get("/count", response_model=CountUser)
def count_users(session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]): 
    return service.count_user()

@router.get("/", response_model=List[UserInfo])
def get_users_list(session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]): 
    return service.get_list()

@router.get("/{id}", response_model=UserDetails)
def get_user(id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]): 
    user = service.get_by_id(id)
    if user is None: raise NotFoundError("User not found")
    return user

@router.post("/", response_model=UserInfo)
def create_user(user: BaseUser, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]): 
    user.password = get_password_hash(user.password)
    return service.add(user)

@router.put("/{id_user}", response_model=UserInfo) 
def update_user(id_user: UUID, user: BaseUser, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    if service.get_by_id(id_user) is None: raise NotFoundError("User not found")
    user.password = get_password_hash(user.password)
    return service.put_update(id_user, user)

@router.delete("/{user_id}", response_model=UserInfo) 
def delete_user(user_id: UUID, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    if service.get_by_id(user_id) is None: raise NotFoundError("User not found")
    return service.deactivate(user_id)

@router.post("/filter", response_model=List[UserInfo]) 
def filter_user(data: FilterUser, session: session_user, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="admin"))]):
    return service.filter_user(filters=data)
    