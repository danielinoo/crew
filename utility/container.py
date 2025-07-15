from dependency_injector import containers, providers
from repository.user_repository import UserRepository
from service.auth_service import AuthService
from service.user_service import UserService
from database.database_manager import db_manager

# class Container(containers.DeclarativeContainer):
#     wiring_config = containers.WiringConfiguration(
#         packages=["routes"]  # o modules=["routes.auth_route"] se vuoi essere preciso
#     )


#         # ✅ Passa la session al repository
#     user_repository = providers.Factory(
#         UserRepository,
#         session=db_session
#     )

#     auth_service = providers.Factory(
#         AuthService,
#         user_repository=user_repository,
#     )

#     user_service = providers.Factory(
#         UserService,
#         user_repository=user_repository
#     )



class Container(containers.DeclarativeContainer):
    wiring_config = containers.WiringConfiguration(
        modules=["routes.auth_route", "routes.user_route"]
    )

    db_session = providers.Factory(db_manager.get_session)

    user_repository = providers.Factory(UserRepository)

    auth_service = providers.Factory(AuthService, user_repository=user_repository)

    user_service = providers.Factory(UserService, user_repository=user_repository)
