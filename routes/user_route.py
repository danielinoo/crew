from typing import List
from uuid import UUID
from fastapi import APIRouter, HTTPException
from utility.exceptions import NotFoundError
from utility.security import get_password_hash
from service.user_service import UserService
from utility.dependencies import session_user
from schema.all_schemas import BaseUser, FilterInput, FilterUser , TypeUserFilter, UserDetails, UserInfo


router = APIRouter(prefix="/users", tags=["users"],
)

service = UserService()

@router.get("/count")
def count_users():
    return service.count_user()


@router.get("/", response_model=List[UserInfo])
def get_ship_list():
    return service.get_list()


@router.get("/{id}", response_model= UserDetails)
def get_ship(id: UUID):
    ship = service.get_by_id(id)
    if ship is None:
        raise NotFoundError("User not found")
    return ship
@router.post("/")
def create_user(user: BaseUser):
    try:
        validated_user : BaseUser = BaseUser.model_validate(user)
    
    except Exception as e:
    
        raise HTTPException(status_code=400, detail="Errore di validazione")
    validated_user.password= get_password_hash(validated_user.password)
    return service.add(validated_user)



@router.put("/{id_user}")
def update_user(id_user: str, session : session_user, user : BaseUser):
        
       
        try:
            validated_user : BaseUser = BaseUser.model_validate(user)
            print(f"Schema validato: {validated_user.model_dump_json}")

        except Exception as e:
            print(f"ERRORE VAL {e}")
            raise HTTPException(status_code=400, detail="Errore di validazione")
    
        validated_user.password= get_password_hash(validated_user.password)
        
        updated_user = service.put_update(id_user, validated_user)
        
        if updated_user == None:
             return False
        return True


@router.delete("/{user_id}")
def delete_user(user_id: UUID):
    return service.deactivate(user_id)

@router.post("/filter", response_model=List[UserInfo])
def filter_user(data: FilterUser):
    return service.filter_user(filters=data)
    