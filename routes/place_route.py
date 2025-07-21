from uuid import UUID
from dependency_injector.wiring import Provide  #Provide: serve per indicare quale dipendenza (es. un service) dev'essere iniettata automaticamente
from fastapi import APIRouter, Depends, HTTPException, Response, Request #apirouter serve per creare un gruppo di endpoint , Depends serve per gestire dipendenze


from utility.dependencies import session_user
from utility.container import Container
from schema.place_schema import PlaceBaseSchema
from service.place_service import PlaceService

router = APIRouter(prefix="/place",tags=["place"],
)

place_service = PlaceService()



@router.get("/", response_model=list[PlaceBaseSchema])
def list_cabins():
    return place_service.get_list()

@router.get("/{place_id}", response_model=PlaceBaseSchema)
def get_place(place_id: UUID):
    place = place_service.get_by_id(place_id)
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")
    return place


@router.put("/{place_id}", response_model=PlaceBaseSchema)
def update_place(place_id: UUID, place_data: PlaceBaseSchema):
    place = place_service.put_update(place_id, place_data)
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")
    return place


@router.delete("/{place_id}")
def delete_place(place_id: UUID):
    deleted_place = place_service.remove_by_id(place_id)
    if not deleted_place:
        raise HTTPException(status_code=404, detail="Place not found")
    return deleted_place



@router.post("/")
def create_place(place_data: PlaceBaseSchema):
    return place_service.add(place_data)