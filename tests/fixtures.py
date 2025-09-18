# from unittest.mock import AsyncMock, patch
# from uuid import uuid4
# from fastapi import FastAPI
# from fastapi.testclient import TestClient
# import pytest
# from utility.exceptions import AuthError, Forbidden

# authorized_user = UserSchema(
#     id=str(uuid4()),
#     email="admin@email.it",
#     password="ciaociao",
#     type_user="admin"
# )

# unauthorized_user = UserSchema(
#     id=str(uuid4()),
#     email="admin@email.it",
#     password="ciaociao",
#     type_user="customer"
# )

# @pytest.fixture
# def mock_session_user_middleware_success():
#     with patch('utility.dependencies.get_current_user') as current_user:
#         current_user.return_value = authorized_user
#         yield current_user

# @pytest.fixture
# def mock_session_user_middleware_success(monkeypatch):
#     async def _mock_get_current_user(request, session=None):
#         class FakeUser:
#             id=str(uuid4()),
#             email="admin@email.it",
#             password="ciaociao",
#             type_user="admin"
#         request.state.user = FakeUser()
#         return FakeUser()
#     monkeypatch.setattr("utility.dependencies.get_current_user", _mock_get_current_user)
#     return _mock_get_current_user

# @pytest.fixture
# def mock_session_user_middleware_error():
#     with patch('utility.dependencies.get_current_user', new=AsyncMock(side_effect=AuthError("Token non presente"))) as current_user:
#         yield current_user
    
# @pytest.fixture
# def mock_authorization_success():
#     with patch('utility.dependencies.is_user_authorized') as current_user:
#         yield current_user

# @pytest.fixture
# def mock_authorization_success(monkeypatch):
#     def mock_is_user_authorized(role: str):
#         async def dependency(*args, **kwargs):
#             class FakeUser:
#                 id=str(uuid4()),
#                 email="admin@email.it",
#                 password="ciaociao",
#                 type_user="admin"
#             return FakeUser()
#         return dependency
#     monkeypatch.setattr("routes.cruise_routes.is_user_authorized", mock_is_user_authorized)
#     return mock_is_user_authorized

# @pytest.fixture
# def mock_authorization_error():
#     with patch('utility.dependencies.is_user_authorized') as user:
#         user.side_effect = Forbidden("Utente non autorizzato")
#         yield user

# def create_app() -> FastAPI:
#     app = FastAPI()
#     from routes.list_routes import main_routers
#     app.include_router(main_routers)
#     return app

# @pytest.fixture
# def client_mocked_session_user(mock_session_user_middleware_success, mock_authorization_success):
#     # mock_authorization_success.return_value = authorized_user
#     # app.add_middleware(mock_session_user_middleware_success)
#     # app.add_middleware(mock_authorization_success)
#     app = create_app()
#     return TestClient(app)

# @pytest.fixture
# def client_mocked_session_user_unauthorized(mock_session_user_middleware_success, mock_authorization_error):
#     return TestClient(app)

# @pytest.fixture
# def client_mocked_session_user_error(mock_session_user_middleware_error):
#     return TestClient(app)

