from fastapi import APIRouter
from routes.auth_route import router as auth_router
from routes.auth_route import router as user_router
from routes.cruise_routes import router as cruise_router
from routes.ship_routes import router as ship_router
from routes.itinerary_routes import router as itinerary_router
from routes.destination_routes import router as destination_router

#contenitore principale di router

main_routers = APIRouter()
router_list = [auth_router,user_router, cruise_router, ship_router, itinerary_router, destination_router]




#Assegna un tag per la documentazione
for router in router_list:
    main_routers.include_router(router, tags=["routes"])
