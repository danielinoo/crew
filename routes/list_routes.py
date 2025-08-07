from fastapi import APIRouter
from routes.auth_route import router as auth_router
from routes.user_route import router as user_router
from routes.cruise_routes import router as cruise_router
from routes.customer_route import router as customer_router
from routes.reservation_route import router as reservation_router
from routes.cabin_route import router as cabin_router
from routes.place_route import router as place_router
from routes.ship_routes import router as ship_router
from routes.itinerary_routes import router as itinerary_router
from routes.destination_routes import router as destination_router
from routes.file_route import router as file_router
#contenitore principale di router

main_routers = APIRouter(prefix="/api/v0")
router_list = [auth_router,
               user_router, 
               cruise_router,
               customer_router,
               reservation_router,
               cabin_router,
               place_router,
               ship_router,
               itinerary_router,
               destination_router,
               file_router]



#Assegna un tag per la documentazione
for router in router_list:
    main_routers.include_router(router, tags=["routes"])
