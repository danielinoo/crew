from fastapi import APIRouter, Depends, HTTPException
from dependency_injector.wiring import inject, Provide
from service.user_service import UserService
from utility.container import Container

router = APIRouter(prefix="/users", tags=["users"])

#prova
@router.get("/{user_id}")
@inject
def get_user(
    user_id: str,
    user_service: UserService = Depends(Provide[Container.user_service])
):
    user = user_service.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
