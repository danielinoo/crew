from datetime import datetime
from unittest.mock import patch
from uuid import uuid4
from fastapi.exceptions import ResponseValidationError
import pytest
from models.user import User
from routes.list_routes import main_routers
from fastapi import FastAPI
from fastapi.testclient import TestClient
from schema.all_schemas import CountUser, UserDetails, UserInfo

app = FastAPI()
app.include_router(main_routers)
client = TestClient(app)

base_url = "/api/v0/users"

mock_countUsers = CountUser(
    count = 10,
    count_active = 9,
    count_inactive = 1,
    admin_total = 3,
    admin_active = 3,
    admin_inactive = 0 ,
    marketing_total = 2,
    marketing_active = 2,
    marketing_inactive = 0,
    customer_total = 5,
    customer_active = 4,
    customer_inactive = 1
)

userInfo = UserInfo(
    id = uuid4(),
    email = "email@email.com",
    type_user = "customer",
    is_enabled = True
)

userDetails = UserDetails(
    id = uuid4(),
    created_at = datetime.now(),
    updated_at = datetime.now(),
    email = "email@email.com",
    type_user = "customer",
    is_enabled = True
)

baseUser = {
    "email": "email@email.com",
    "type_user": "customer",
    "password": "passwordTest"
}

filterUser = {"type_user": "customer"}

user_id = uuid4()

@patch('routes.user_route.service')
def test_count_users_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.get(f"{base_url}/count")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.count_user.assert_not_called()

@patch('routes.user_route.service')
def test_count_users_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.get(f"{base_url}/count")
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.count_user.assert_not_called()

@patch('routes.user_route.service')
def test_count_users_successful(mock_service, client_mocked_session_user_marketing):
    """ Should return 200 OK """
    mock_service.count_user.return_value = mock_countUsers
    response = client_mocked_session_user_marketing.get(f"{base_url}/count")
    assert response.status_code == 200
    mock_service.count_user.assert_called_once()

@patch('routes.user_route.service')
def test_count_users_isnone(mock_service, client_mocked_session_user_marketing):
    """ Should raise ResponseValidationError when count_user is None """
    mock_service.count_user.return_value = None
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user_marketing.get(f"{base_url}/count")
    mock_service.count_user.assert_called_once()
    
@patch('routes.user_route.service')
def test_count_users_invalid_resp(mock_service, client_mocked_session_user_marketing):
    """ Should raise ResponseValidationError when count_user response is invalid """
    mock_service.count_user.return_value = []
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user_marketing.get(f"{base_url}/count")
    mock_service.count_user.assert_called_once()
    
@patch('routes.user_route.service')
def test_get_users_list_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.get(base_url)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_list.assert_not_called()

@patch('routes.user_route.service')
def test_get_users_list_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.get(base_url)
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.get_list.assert_not_called()

@patch('routes.user_route.service')
def test_get_users_list_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK with a list of UserInfo objs """
    mock_service.get_list.return_value = [userInfo, userInfo]
    response = client_mocked_session_user.get(base_url)
    assert response.status_code == 200
    mock_service.get_list.assert_called_once()

@patch('routes.user_route.service')
def test_get_users_list_empty_list(mock_service, client_mocked_session_user):
    """ Should return 200 OK with an empty list """
    mock_service.get_list.return_value = []
    response = client_mocked_session_user.get(base_url)
    assert response.status_code == 200
    mock_service.get_list.assert_called_once()

@patch('routes.user_route.service')
def test_get_users_list_isnone(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError when get_list returns None """
    mock_service.get_list.return_value = None
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.get(base_url)
    mock_service.get_list.assert_called_once()

@patch('routes.user_route.service')
def test_get_users_list_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError when get_list response is invalid """
    mock_service.get_list.return_value = userInfo
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.get(base_url)
    mock_service.get_list.assert_called_once()

@patch('routes.user_route.service')
def test_get_user_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.get(f"{base_url}/{user_id}")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_by_id.assert_not_called()

@patch('routes.user_route.service')
def test_get_user_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.get(f"{base_url}/{user_id}")
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.get_by_id.assert_not_called()

@patch('routes.user_route.service')
def test_get_user_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK with a UserDetails obj """
    mock_service.get_by_id.return_value = userDetails
    response = client_mocked_session_user.get(f"{base_url}/{user_id}")
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()

@patch('routes.user_route.service')
def test_get_user_invalid_id(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    response = client_mocked_session_user.get(f"{base_url}/{123}")
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()

@patch('routes.user_route.service')
def test_get_user_isnone(mock_service, client_mocked_session_user):
    """ Should return 404 NotFoundError when user is None """
    mock_service.get_by_id.return_value = None
    response = client_mocked_session_user.get(f"{base_url}/{user_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"
    mock_service.get_by_id.assert_called_once()

@patch('routes.user_route.service')
def test_get_user_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError when get_by_id response is invalid """
    mock_service.get_by_id.return_value = []
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.get(f"{base_url}/{user_id}")
    mock_service.get_by_id.assert_called_once()

@patch('routes.user_route.service')
@patch('routes.user_route.get_password_hash')
def test_create_user_no_session(mock_hashing, mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.post(base_url, json=baseUser)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_hashing.assert_not_called()
    mock_service.add.assert_not_called()

@patch('routes.user_route.service')
@patch('routes.user_route.get_password_hash')
def test_create_user_unauthorized(mock_hashing, mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.post(base_url, json=baseUser)
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_hashing.assert_not_called()
    mock_service.add.assert_not_called()

@patch('routes.user_route.service')
@patch('routes.user_route.get_password_hash')
def test_create_user_successful(mock_hashing, mock_service, client_mocked_session_user):
    """ Should return 200 OK and a UserInfo obj """
    mock_hashing.return_value = "expected_hashed_password"
    mock_service.add.return_value = userInfo
    response = client_mocked_session_user.post(base_url, json=baseUser)
    assert response.status_code == 200
    mock_hashing.assert_called_once_with("passwordTest")
    mock_service.add.assert_called_once()
    args, _ = mock_service.add.call_args
    user_arg = args[0]
    assert user_arg.password == "expected_hashed_password"

@patch('routes.user_route.service')
@patch('routes.user_route.get_password_hash')
def test_create_user_invalid_body(mock_hashing, mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity when request body is invalid """
    invalid_body = {"id": 1}
    response = client_mocked_session_user.post(base_url, json=invalid_body)
    assert response.status_code == 422
    mock_hashing.assert_not_called()
    mock_service.add.assert_not_called()

@patch('routes.user_route.service')
@patch('routes.user_route.get_password_hash')
def test_create_user_invalid_response(mock_hashing, mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_hashing.return_value = "expected_hashed_password"
    mock_service.add.return_value = [userInfo]
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.post(base_url, json=baseUser)
    mock_hashing.assert_called_once_with("passwordTest")
    mock_service.add.assert_called_once()
    args, _ = mock_service.add.call_args
    user_arg = args[0]
    assert user_arg.password == "expected_hashed_password"

@patch('routes.user_route.service')
@patch('routes.user_route.get_password_hash')
def test_create_user_password_empty_str(mock_hashing, mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity when password is empty str """
    baseUser = {
        "email": "email@email.com",
        "type_user": "customer",
        "password": ""
    }
    response = client_mocked_session_user.post(base_url, json=baseUser)
    assert response.status_code == 422
    mock_hashing.assert_not_called()
    mock_service.add.assert_not_called()

@patch('routes.user_route.service')
@patch('routes.user_route.get_password_hash')
def test_update_user_no_session(mock_hashing, mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.put(f"{base_url}/{user_id}", json=baseUser)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_by_id.assert_not_called()
    mock_hashing.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.user_route.service')
@patch('routes.user_route.get_password_hash')
def test_update_user_unauthorized(mock_hashing, mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.put(f"{base_url}/{user_id}", json=baseUser)
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.get_by_id.assert_not_called()
    mock_hashing.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.user_route.service')
@patch('routes.user_route.get_password_hash')
def test_update_user_successful(mock_hashing, mock_service, client_mocked_session_user):
    """ Should return 200 OK and a UserInfo obj """
    mock_service.get_by_id.return_value = User()
    mock_hashing.return_value = "expected_hashed_password"
    mock_service.put_update.return_value = userInfo
    response = client_mocked_session_user.put(f"{base_url}/{user_id}", json=baseUser)
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()
    mock_hashing.assert_called_once_with("passwordTest")
    mock_service.put_update.assert_called_once()

@patch('routes.user_route.service')
@patch('routes.user_route.get_password_hash')
def test_update_user_invalid_id(mock_hashing, mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    user_id = 123
    response = client_mocked_session_user.put(f"{base_url}/{user_id}", json=baseUser)
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_hashing.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.user_route.service')
@patch('routes.user_route.get_password_hash')
def test_update_user_invalid_body(mock_hashing, mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    baseUser = {        
        "email": "email@email.com",
        "type_user": "customer",
        "password": 244665
    }
    response = client_mocked_session_user.put(f"{base_url}/{user_id}", json=baseUser)
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_hashing.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.user_route.service')
@patch('routes.user_route.get_password_hash')
def test_update_user_empty_str(mock_hashing, mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    baseUser = {        
        "email": "email@email.com",
        "type_user": "customer",
        "password": ""
    }
    response = client_mocked_session_user.put(f"{base_url}/{user_id}", json=baseUser)
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_hashing.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.user_route.service')
@patch('routes.user_route.get_password_hash')
def test_update_user_isnone(mock_hashing, mock_service, client_mocked_session_user):
    """ Should return 404 NotFoundError and message User not found """
    mock_service.get_by_id.return_value = None
    mock_hashing.return_value = "expected_hashed_password"
    mock_service.put_update.return_value = userInfo
    response = client_mocked_session_user.put(f"{base_url}/{user_id}", json=baseUser)
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"
    mock_service.get_by_id.assert_called_once()
    mock_hashing.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.user_route.service')
@patch('routes.user_route.get_password_hash')
def test_update_user_response_validation(mock_hashing, mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.get_by_id.return_value = User()
    mock_hashing.return_value = "expected_hashed_password"
    mock_service.put_update.return_value = [mock_countUsers]
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.put(f"{base_url}/{user_id}", json=baseUser)
    mock_service.get_by_id.assert_called_once()
    mock_hashing.assert_called_once_with("passwordTest")
    mock_service.put_update.assert_called_once()

@patch('routes.user_route.service')
def test_delete_user_no_session(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.delete(f"{base_url}/{user_id}")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_by_id.assert_not_called()
    mock_service.deactivate.assert_not_called()

@patch('routes.user_route.service')
def test_delete_user_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.delete(f"{base_url}/{user_id}")
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.get_by_id.assert_not_called()
    mock_service.deactivate.assert_not_called()

@patch('routes.user_route.service')
def test_delete_user_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK and a UserInfo obj """
    mock_service.get_by_id.return_value = User()
    mock_service.deactivate.return_value = userInfo
    response = client_mocked_session_user.delete(f"{base_url}/{user_id}")
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_called_once()

@patch('routes.user_route.service')
def test_delete_user_invalid_id(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    user_id = 123
    response = client_mocked_session_user.delete(f"{base_url}/{user_id}")
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.deactivate.assert_not_called()

@patch('routes.user_route.service')
def test_delete_user_successful(mock_service, client_mocked_session_user):
    """ Should return 404 NotFoundError """
    mock_service.get_by_id.return_value = None
    response = client_mocked_session_user.delete(f"{base_url}/{user_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_not_called()

@patch('routes.user_route.service')
def test_delete_user_response_validation(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.get_by_id.return_value = User()
    mock_service.deactivate.return_value = mock_countUsers
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.delete(f"{base_url}/{user_id}")
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_called_once()

@patch('routes.user_route.service')
def test_filter_user_no_session(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.post(f"{base_url}/filter", json=filterUser)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.filter_user.assert_not_called()

@patch('routes.user_route.service')
def test_filter_user_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.post(f"{base_url}/filter", json=filterUser)
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.filter_user.assert_not_called()

@patch('routes.user_route.service')
def test_filter_user_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK with a list of UserInfo objs """
    mock_service.filter_user.return_value = [userInfo, userInfo]
    response = client_mocked_session_user.post(f"{base_url}/filter", json=filterUser)
    assert response.status_code == 200
    mock_service.filter_user.assert_called_once()

@patch('routes.user_route.service')
def test_filter_user_empty_list(mock_service, client_mocked_session_user):
    """ Should return 200 OK with an empty list """
    mock_service.filter_user.return_value = []
    response = client_mocked_session_user.post(f"{base_url}/filter", json=filterUser)
    assert response.status_code == 200
    mock_service.filter_user.assert_called_once()

@patch('routes.user_route.service')
def test_filter_user_invalid_body(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    filterUser = {"type_customer": 123}
    response = client_mocked_session_user.post(f"{base_url}/filter", json=filterUser)
    assert response.status_code == 422
    mock_service.filter_user.assert_not_called()

@patch('routes.user_route.service')
def test_filter_user_response_validation(mock_service, client_mocked_session_user):
    """ Should rairse ResponseValidationError """
    mock_service.filter_user.return_value = [mock_countUsers]
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.post(f"{base_url}/filter", json=filterUser)
    mock_service.filter_user.assert_called_once()
