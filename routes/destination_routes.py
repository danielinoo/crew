from fastapi import APIRouter

from service.destination_service import DestinationService


router = APIRouter(
    prefix="/destination",
    tags=["destination"]
)

destination_service = DestinationService()

