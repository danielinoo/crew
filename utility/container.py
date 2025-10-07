from dependency_injector import containers, providers
from repository.user_repository import UserRepository
from service.auth_service import AuthService
from service.user_service import UserService
from database.database_manager import db_manager

class Container(containers.DeclarativeContainer):
    wiring_config = containers.WiringConfiguration(
        modules=["routes.auth_route", "routes.user_route"]
    )

    db_session = providers.Factory(db_manager.get_session)

    user_repository = providers.Factory(UserRepository)

    auth_service = providers.Factory(AuthService, user_repository=user_repository)

    user_service = providers.Factory(UserService, user_repository=user_repository)
