from typing import Annotated
from uuid import UUID
from dependency_injector.wiring import Provide  #Provide: serve per indicare quale dipendenza (es. un service) dev'essere iniettata automaticamente
from fastapi import APIRouter, Depends, HTTPException, Response, Request #apirouter serve per creare un gruppo di endpoint , Depends serve per gestire dipendenze


from schema.all_schemas import PlaceCreationSchema, PlaceDB, UserSchema,PlaceBaseSchema,DestinationCreationSchema
from utility.dependencies import is_user_authorized, session_user
from utility.container import Container
from schema.all_schemas import PlaceBaseSchema
from service.place_service import PlaceService
from service.destination_service import DestinationService

router = APIRouter(prefix="/place",tags=["place"],
)

place_service = PlaceService()
des_service = DestinationService()



@router.get("/")
def list_cabins():
    return place_service.get_list()

@router.get("/{place_id}",response_model=PlaceDB)
def get_place(place_id: UUID):
    place = place_service.get_by_id(place_id)
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")
    return place


@router.put("/{place_id}")
def update_place(place_id: UUID, place_data: PlaceBaseSchema, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    place = place_service.put_update(place_id, place_data)
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")
    return place


@router.delete("/{place_id}")
def delete_place(place_id: UUID, authorization: Annotated[UserSchema | None, Depends(is_user_authorized(role="marketing"))]):
    deleted_place = place_service.deactivate(place_id)
    if not deleted_place:
        raise HTTPException(status_code=404, detail="Place not found")
    return deleted_place



@router.post("/{desti_id}")
def create_place(desti_id : UUID, place_data: PlaceBaseSchema):
    destination : DestinationCreationSchema = des_service.get_by_id(desti_id)
    if destination is None:
            raise ValueError("Destination not found")
    newPlace : PlaceCreationSchema = PlaceCreationSchema(destination_id= desti_id,**place_data.model_dump())
    return place_service.add(newPlace)