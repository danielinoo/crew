
from unittest.mock import patch
from uuid import uuid4
from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest
from models.place import Place
from routes.list_routes import main_routers
from schema.all_schemas import placeBase

app = FastAPI()
app.include_router(main_routers)
client = TestClient(app)

base_url = "/api/v0/place"

place_id = uuid4()

mocked_inputUpdate = {"name_place": "string"}

mocked_placeBase = placeBase(
    place_id=uuid4(),
    place_name="name",
    is_enabled=True
)

@patch('routes.place_route.place_service')
def test_update_place_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.put(f"{base_url}/{place_id}", json=mocked_inputUpdate)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()
 
@patch('routes.place_route.place_service')
def test_update_place_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.put(f"{base_url}/{place_id}", json=mocked_inputUpdate)
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.place_route.place_service')
def test_update_place_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK """
    mock_service.get_by_id.return_value = Place()
    mock_service.put_update.return_value = mocked_placeBase
    response = client_mocked_session_user.put(f"{base_url}/{place_id}", json=mocked_inputUpdate)
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_called_once()

@patch('routes.place_route.place_service')
def test_update_place_invalid_id(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    place_id = 123
    response = client_mocked_session_user.put(f"{base_url}/{place_id}", json=mocked_inputUpdate)
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.place_route.place_service')
def test_update_place_invalid_body(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_inputUpdate = {"name_place": 1}
    response = client_mocked_session_user.put(f"{base_url}/{place_id}", json=mocked_inputUpdate)
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.place_route.place_service')
def test_update_place_isnone(mock_service, client_mocked_session_user):
    """ Should return 404 NotFoundError with message "Place not found" """
    mock_service.get_by_id.return_value = None
    response = client_mocked_session_user.put(f"{base_url}/{place_id}", json=mocked_inputUpdate)
    assert response.status_code == 404
    assert response.json()["detail"] == "Place not found"
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_not_called()

@patch('routes.place_route.place_service')
def test_update_place_typeError(mock_service, client_mocked_session_user):
    """ Should return 404 NotFoundError with message "Place not found" """
    mock_service.get_by_id.return_value = []
    with pytest.raises(TypeError):
        client_mocked_session_user.put(f"{base_url}/{place_id}", json=mocked_inputUpdate)
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_not_called()

