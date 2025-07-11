# app/core/container.py
from dependency_injector import containers, providers
from repository.user_repository import UserRepository
from service.auth_service import AuthService

class Container(containers.DeclarativeContainer):
    wiring_config = containers.WiringConfiguration(
        modules=[
            "app.api.v1.endpoints.auth",  # i servizi
        ]
    )

    # Repository
    user_repository = providers.Factory(UserRepository)

    # Service
    auth_service = providers.Factory(
        AuthService,
        user_repository=user_repository
    )
