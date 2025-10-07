
from datetime import datetime, timedelta, timezone
from unittest.mock import patch
from uuid import uuid4
from fastapi import FastAPI
from fastapi.exceptions import ResponseValidationError
from fastapi.testclient import TestClient
import pytest
from models.customer import Customer
from routes.list_routes import main_routers
from schema.all_schemas import UserInfo, UserSchema
from httpx import ASGITransport, AsyncClient

app = FastAPI()
app.include_router(main_routers)
client = TestClient(app)

base_url = "/api/v0/auth"

mock_signin = {
    "email__eq": "email@email.com",
    "password": "password123"
}

mock_signup = {
    "email": "email@email.com",
    "password": "password123",
    "type_user": "customer",
    "name_customer": "name",
    "surname": "surname",
    "date_birth": datetime.now().isoformat(),
    "address_customer": "address"
}

mock_userSchema = UserSchema(
    id = uuid4(),
    email = "email@email.com",
    type_user = "customer"
)

mock_userInfo = UserInfo(
    email="email@email.com",
    id=uuid4(),
    is_enabled=True,
    type_user="customer"
)

@patch("routes.auth_route.IS_PRODUCTION", True)
@patch('routes.auth_route.auth_service')
@patch('routes.auth_route.create_access_token')
def test_sign_in_successful_production(mock_create_access_token, mock_auth_service):
    """ Should return 200 OK with ... """
    mock_auth_service.sign_in.return_value = mock_userSchema
    fake_token = "fake.jwt.token"
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=30)
    mock_create_access_token.return_value = (fake_token, expires_at)
    response = client.post(f"{base_url}/sign-in", json=mock_signin)
    assert response.status_code == 200
    mock_auth_service.sign_in.assert_called_once()
    mock_create_access_token.assert_called_once()
    body = response.json()
    assert "user_info" in body
    assert body["user_info"]["email"] == mock_userSchema.email
    cookie_header = response.headers.get("set-cookie", "")
    assert "session=" in cookie_header
    assert f"session={fake_token}" in cookie_header
    assert "HttpOnly" in cookie_header
    assert "Secure" in cookie_header
    assert "SameSite=none" in cookie_header

@patch("routes.auth_route.IS_PRODUCTION", False)
@patch('routes.auth_route.auth_service')
@patch('routes.auth_route.create_access_token')
def test_sign_in_successful_not_production(mock_create_access_token, mock_auth_service):
    """ Should return 200 OK with ... """
    mock_auth_service.sign_in.return_value = mock_userSchema
    fake_token = "fake.jwt.token"
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=30)
    mock_create_access_token.return_value = (fake_token, expires_at)
    response = client.post(f"{base_url}/sign-in", json=mock_signin)
    assert response.status_code == 200
    mock_auth_service.sign_in.assert_called_once()
    mock_create_access_token.assert_called_once()
    body = response.json()
    assert "user_info" in body
    assert body["user_info"]["email"] == mock_userSchema.email
    cookie_header = response.headers.get("set-cookie", "")
    assert "session=" in cookie_header
    assert f"session={fake_token}" in cookie_header
    assert "HttpOnly" in cookie_header
    assert "Secure" not in cookie_header
    assert "SameSite=lax" in cookie_header

@patch('routes.auth_route.auth_service')
@patch('routes.auth_route.create_access_token')
def test_sign_in_invalid_body(mock_create_access_token, mock_auth_service):
    """ Should return 422 Unprocessable Entity """
    response = client.post(f"{base_url}/sign-in", json=mock_signup)
    assert response.status_code == 422
    mock_auth_service.sign_in.assert_not_called()
    mock_create_access_token.assert_not_called()

@patch('routes.auth_route.auth_service')
@patch('routes.auth_route.create_access_token')
def test_sign_in_user_isnone(mock_create_access_token, mock_auth_service):
    """ Should raise TypeError """
    mock_auth_service.sign_in.return_value = None
    with pytest.raises(TypeError):
        client.post(f"{base_url}/sign-in", json=mock_signin)
    mock_auth_service.sign_in.assert_called_once()
    mock_create_access_token.assert_not_called()
   
@patch('routes.auth_route.auth_service')
@patch('routes.auth_route.create_access_token')
def test_sign_in_user_invalid_response(mock_create_access_token, mock_auth_service):
    """ Should raise TypeError """
    mock_auth_service.sign_in.return_value = mock_userInfo
    with pytest.raises(TypeError):
        client.post(f"{base_url}/sign-in", json=mock_signin)
    mock_auth_service.sign_in.assert_called_once()
    mock_create_access_token.assert_not_called()

@patch('routes.auth_route.auth_service')
@patch('routes.auth_route.create_access_token')
def test_sign_in_token_creation_error(mock_create_access_token, mock_auth_service):
    """ Should raise Exception """
    mock_auth_service.sign_in.return_value = mock_userSchema
    mock_create_access_token.side_effect = Exception
    with pytest.raises(Exception):
        response = client.post(f"{base_url}/sign-in", json=mock_signin)
        assert response.status_code == 500
    mock_auth_service.sign_in.assert_called_once()
    mock_create_access_token.assert_called_once()
   
@patch('routes.auth_route.customer_service')
@patch('routes.auth_route.auth_service')
def test_sign_up_successful(mock_auth_service, mock_customer_service):
    """ Should return 200 OK and a UserInfo obj """
    mock_auth_service.registration.return_value = mock_userInfo
    mock_customer_service.create.return_value = Customer()
    response = client.post(f"{base_url}/sign-up", json=mock_signup)
    assert response.status_code == 200
    mock_auth_service.registration.assert_called_once()
    mock_customer_service.create.assert_called_once()

@patch('routes.auth_route.customer_service')
@patch('routes.auth_route.auth_service')
def test_sign_up_response_validation_error(mock_auth_service, mock_customer_service):
    """ Should raise ResponseValidationError when response schema is invalid """
    mock_auth_service.registration.return_value = mock_userSchema
    mock_customer_service.create.return_value = Customer()
    with pytest.raises(ResponseValidationError):
        client.post(f"{base_url}/sign-up", json=mock_signup)
    mock_auth_service.registration.assert_called_once()
    mock_customer_service.create.assert_called_once()

@patch('routes.auth_route.customer_service')
@patch('routes.auth_route.auth_service')
def test_sign_up_typeError(mock_auth_service, mock_customer_service):
    """ Should raise TypeError when user is None """
    mock_auth_service.registration.return_value = None
    with pytest.raises(TypeError):
        client.post(f"{base_url}/sign-up", json=mock_signup)
    mock_auth_service.registration.assert_called_once()
    mock_customer_service.create.assert_not_called()

@patch('routes.auth_route.customer_service')
@patch('routes.auth_route.auth_service')
def test_sign_up_invalid_body(mock_auth_service, mock_customer_service):
    """ Should return 422 Unprocessable Entity """
    mock_signup["address_customer"] = 123
    mock_auth_service.registration.return_value = mock_userInfo
    mock_customer_service.create.return_value = Customer()
    response = client.post(f"{base_url}/sign-up", json=mock_signup)
    assert response.status_code == 422
    mock_auth_service.registration.assert_not_called()
    mock_customer_service.create.assert_not_called()

@pytest.mark.parametrize('anyio_backend', ['asyncio'])
async def test_get_me_successful(anyio_backend, client_valid_session):
    """ Should return 200 OK """
    response = await client_valid_session.get(f"{base_url}/me")
    assert response.status_code == 200

@pytest.mark.parametrize('anyio_backend', ['asyncio'])
async def test_get_me_no_session(anyio_backend, client_invalid_session):
    """ Should return 401 AuthError and message Token non presente """
    response = await client_invalid_session.get(f"{base_url}/me")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    
@pytest.mark.parametrize('anyio_backend', ['asyncio'])
async def test_logout_successful(anyio_backend,client_valid_session):
    """ Should return 200 OK and delete session cookie """ 
    response = await client_valid_session.post(f"{base_url}/logout")
    assert response.status_code == 200
    assert response.json()["detail"] == "Logged out"
    set_cookie = response.headers.get("set-cookie")
    assert set_cookie is not None
    assert "session=" in set_cookie
    assert "Max-Age=0" in set_cookie or "Expires=" in set_cookie

@pytest.mark.parametrize('anyio_backend', ['asyncio'])
async def test_logout_successful(anyio_backend,client_invalid_session):
    """ Should return 401 AuthError and message Token non presente """ 
    response = await client_invalid_session.post(f"{base_url}/logout")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"