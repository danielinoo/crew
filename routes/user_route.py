from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Request
from dependency_injector.wiring import inject, Provide
from utility.security import get_password_hash
from service.user_service import UserService
from utility.container import Container
from utility.dependencies import session_user
from schema.all_schemas import BaseUser


router = APIRouter(prefix="/users", tags=["users"],
)

service = UserService()

@router.get("/count")
def countUsers():
    return service.count_user()


#prova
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
def delete_cruise(user_id: UUID):
    return service.deactivate(user_id)
