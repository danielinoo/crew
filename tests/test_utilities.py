from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, create_autospec, patch
from uuid import uuid4
from fastapi import Request
from database.database_manager import SECRET_KEY
from models.user import User
from schema.all_schemas import UserSchema
from utility.dependencies import get_current_user, is_user_authorized
from utility.exceptions import AuthError, Forbidden
from utility.security import ALGORITHM, create_access_token, get_password_hash, verify_password
from jose import jwt
import pytest

def test_password_hash_and_verify():
    raw_password = "securePassword123"
    hashed = get_password_hash(raw_password)
    assert isinstance(hashed, str)
    assert hashed != raw_password
    assert verify_password(raw_password, hashed) is True
    assert verify_password("wrongPassword", hashed) is False

def test_hash_is_different_each_time():
    pw = "somepassword"
    hash1 = get_password_hash(pw)
    hash2 = get_password_hash(pw)
    assert hash1 != hash2

def test_create_access_token_expires_delta():
    subject = {"id": str(uuid4()), "email": "email@email.com", "type_user": "customer"}
    expires_delta = timedelta(minutes=30)
    token, expire = create_access_token(subject, expires_delta)
    expected_expire = datetime.now(timezone.utc) + expires_delta
    assert abs((expire -expected_expire).total_seconds()) < 2
    decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    assert decoded["id"] == subject["id"]
    assert decoded["email"] == "email@email.com"
    assert decoded["type_user"] == "customer"
    assert decoded["exp"] == int(expire.timestamp())
    assert isinstance(token, str)
    assert isinstance(expire, datetime)

@patch('utility.security.ACCESS_TOKEN_EXPIRE_MINUTES', 15)
def test_create_access_token_no_expires_delta():
    subject = {"id": str(uuid4()), "email": "email@email.com", "type_user": "customer"}
    token, expire = create_access_token(subject)
    expected_expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    assert abs((expire -expected_expire).total_seconds()) < 2
    decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    assert decoded["id"] == subject["id"]
    assert decoded["email"] == "email@email.com"
    assert decoded["type_user"] == "customer"
    assert decoded["exp"] == int(expire.timestamp())
    assert isinstance(token, str)
    assert isinstance(expire, datetime)

@pytest.mark.parametrize('anyio_backend', ['asyncio'])
async def test_get_current_user_no_session(anyio_backend):
    request = Request(scope={"type": "http"})
    with pytest.raises(AuthError) as e:
        await get_current_user(request, session=None)
    assert "Token non presente" in str(e.value)

@pytest.mark.parametrize('anyio_backend', ['asyncio'])
async def test_get_current_user_expired_token(anyio_backend):
    request = Request(scope={"type": "http"})
    expired_token = jwt.encode({
        "id": str(uuid4()), 
        "email": "email@email.com", 
        "type_user": "customer",
        "exp": int((datetime.now(timezone.utc) - timedelta(hours=1)).timestamp())
    }, SECRET_KEY, algorithm=ALGORITHM)
    with pytest.raises(AuthError) as e:
        await get_current_user(request, session=expired_token)
    assert  "Token non valido" in str(e.value)

@pytest.mark.parametrize('anyio_backend', ['asyncio'])
async def test_get_current_user_invalid_token(anyio_backend):
    request = Request(scope={"type": "http"})
    invalid_token = "thisisnotavalidtoken"
    with pytest.raises(AuthError) as e:
        await get_current_user(request, session=invalid_token)
    assert "Token non valido" in str(e.value)

@pytest.mark.parametrize('anyio_backend', ['asyncio'])
@patch('utility.dependencies.repository')
@patch('service.auth_service.db_manager.get_session')
async def test_get_current_user_not_found(mock_get_session, mock_repository, anyio_backend):
    mock_get_session.return_value.__enter__.return_value = mock_session
    request = Request(scope={"type": "http"})
    token = jwt.encode({
        "id": str(uuid4()), 
        "email": "email@email.com", 
        "type_user": "customer",
        "exp": int((datetime.now(timezone.utc) + timedelta(hours=1)).timestamp())
    }, SECRET_KEY, algorithm=ALGORITHM)
    mock_repository.get_by_email.return_value = None
    with pytest.raises(AuthError) as e:
        await get_current_user(request, session=token)
    assert "utente non trovato" in str(e.value)
    mock_repository.get_by_email.assert_called_once()
    mock_get_session.assert_called_once()

mock_session = MagicMock()

mock_user = create_autospec(User, instance=True)
mock_user.id = uuid4()
mock_user.email = "email@email.com"
mock_user.type_user = "customer"

@pytest.mark.parametrize('anyio_backend', ['asyncio'])
@patch('utility.dependencies.repository')
@patch('service.auth_service.db_manager.get_session')
async def test_get_current_user_successful(mock_get_session, mock_repository, anyio_backend):
    mock_get_session.return_value.__enter__.return_value = mock_session
    request = Request(scope={"type": "http"})
    token = jwt.encode({
        "id": str(uuid4()), 
        "email": "email@email.com", 
        "type_user": "customer",
        "exp": int((datetime.now(timezone.utc) + timedelta(hours=1)).timestamp())
    }, SECRET_KEY, algorithm=ALGORITHM)
    mock_repository.get_by_email.return_value = mock_user
    result = await get_current_user(request, session=token)
    assert result == mock_user
    assert request.state.user == mock_user
    mock_repository.get_by_email.assert_called_once()
    mock_get_session.assert_called_once()

mock_userSchema = create_autospec(UserSchema)
mock_userSchema.type_user = "marketing"

def test_is_user_authorized_correct_role():
    dependency = is_user_authorized("marketing")
    result = dependency(mock_userSchema)
    assert result == mock_userSchema

def test_is_user_authorized_admin():
    mock_userSchema.type_user = "admin"
    dependency = is_user_authorized("marketing")
    result = dependency(mock_userSchema)
    assert result == mock_userSchema

def test_is_user_authorized_forbidden():
    mock_userSchema.type_user = "customer"
    dependency = is_user_authorized("marketing")
    with pytest.raises(Forbidden) as expt:
        dependency(mock_userSchema)
    assert "Utente non autorizzato" in str(expt)
    assert expt.value.status_code == 403