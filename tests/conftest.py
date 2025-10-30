from fastapi import FastAPI, Request
from httpx import ASGITransport, AsyncClient
import pytest
from uuid import uuid4
from fastapi.testclient import TestClient
from schema.all_schemas import UserSchema
from utility.dependencies import get_current_user, is_user_authorized
from routes.list_routes import main_routers
from utility.exceptions import AuthError

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    test_fn = item.obj
    docstring = getattr(test_fn, '__doc__')
    if docstring:
        report.nodeid = docstring

@pytest.fixture
def fake_user():
    return UserSchema(
        id = str(uuid4()),
        email = "admin@email.it",
        type_user = "admin"
    )

@pytest.fixture
def fake_user_marketing():
    return UserSchema(
        id = str(uuid4()),
        email = "admin@email.it",
        type_user = "marketing"
    )

@pytest.fixture
def fake_user_customer():
    return UserSchema(
        id = str(uuid4()),
        email = "admin@email.it",
        type_user = "customer"
    )

app = FastAPI()
app.include_router(main_routers)

# 1) user exists and is authorized
@pytest.fixture
def client_mocked_session_user(fake_user):

    async def override_get_current_user(request: Request, session=None):
        request.state.user = fake_user
        return fake_user

    def override_is_user_authorized(role: str):
        async def dependency(*args, **kwargs):
            return fake_user
        return dependency

    app.dependency_overrides[get_current_user] = override_get_current_user
    app.dependency_overrides[is_user_authorized("admin")] = override_is_user_authorized("admin")
    return TestClient(app)

# 2) user exists but is not authorized
@pytest.fixture
def client_mocked_session_user_unauthorized(fake_user_customer):

    async def override_get_current_user(request: Request, session=None):
        request.state.user = fake_user_customer
        return fake_user_customer

    def override_is_user_authorized(role: str):
        async def dependency(*args, **kwargs):
            return fake_user_customer
        return dependency

    app.dependency_overrides[get_current_user] = override_get_current_user
    app.dependency_overrides[is_user_authorized("admin")] = override_is_user_authorized("admin")
    return TestClient(app)

# 3) user does not exist
@pytest.fixture
def client_mocked_session_user_error():
    
    async def override_get_current_user(request: Request, session=None):
        raise AuthError("Token non presente")
    
    app.dependency_overrides[get_current_user] = override_get_current_user
    return TestClient(app)

# 4) user exists and is authorized marketing
@pytest.fixture
def client_mocked_session_user_marketing(fake_user_marketing):

    async def override_get_current_user(request: Request, session=None):
        request.state.user = fake_user_marketing
        return fake_user_marketing

    def override_is_user_authorized(role: str):
        async def dependency(*args, **kwargs):
            return fake_user_marketing
        return dependency

    app.dependency_overrides[get_current_user] = override_get_current_user
    app.dependency_overrides[is_user_authorized("marketing")] = override_is_user_authorized("marketing")
    return TestClient(app)

@pytest.fixture
async def client_valid_session(fake_user):

    async def override_get_current_user(request: Request, session=None):
        request.state.user = fake_user
        return fake_user

    app.dependency_overrides[get_current_user] = override_get_current_user
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as asyncclient:
        yield asyncclient

@pytest.fixture
async def client_invalid_session():

    async def override_get_current_user(request: Request, session=None):
        raise AuthError("Token non presente")
    
    app.dependency_overrides[get_current_user] = override_get_current_user
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as asyncclient:
        yield asyncclient