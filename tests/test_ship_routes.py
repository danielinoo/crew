from unittest.mock import patch
from uuid import uuid4
from fastapi import FastAPI
from fastapi.exceptions import ResponseValidationError
from fastapi.testclient import TestClient
import pytest
from models.ship import Ship
from routes.list_routes import main_routers
from schema.all_schemas import AllShipInfo, BaseShipSchema

app = FastAPI()
app.include_router(main_routers)
client = TestClient(app)

base_url = "/api/v0/ship"

mocked_baseShipSchema = BaseShipSchema(
    id=uuid4(),
    name_ship="Ocean Explorer",
    gradoconf="5",
    is_enabled=True
)

mocked_allShipInfo = AllShipInfo(
    id=uuid4(),
    name_ship="Ocean Explorer",
    gradoconf="5",
    is_enabled=True,
    cruises=[],
    cabins=[]
)

mocked_shipCreationSchema = {
    "name_ship": "Ocean Explorer",
    "gradoconf": "5"
}

mocked_shipUpdateSchema = {
    "name_ship": "Sea Explorer",
    "gradoconf": "4"
}

mocked_filters_input = {"order": "asc"}

ship_id = uuid4()

@patch('routes.ship_routes.ship_service')
def test_get_ship_list(mock_service):
    """ Should return 200 OK and a list of BaseShipSchema obj """
    mock_service.get_list.return_value = [mocked_baseShipSchema]
    response = client.get(base_url)
    assert response.status_code == 200
    mock_service.get_list.assert_called_once()

@patch('routes.ship_routes.ship_service')
def test_get_ship_empty_list(mock_service):
    """ Should return 200 OK and an empty list  """
    mock_service.get_list.return_value = []
    response = client.get(base_url)
    assert response.status_code == 200
    mock_service.get_list.assert_called_once()

@patch('routes.ship_routes.ship_service')
def test_get_ship_list_none_response(mock_service):
    """ Should raise a ResponseValidationError """
    mock_service.get_list.return_value = None
    with pytest.raises(ResponseValidationError):
        client.get(base_url)
    mock_service.get_list.assert_called_once()

@patch('routes.ship_routes.ship_service')
def test_get_ship_list_invalid_response(mock_service):
    """ Should raise a ResponseValidationError """
    mock_service.get_list.return_value = [{"id": "1", "name": "Ship 1"}]
    with pytest.raises(ResponseValidationError):
        client.get(base_url)
    mock_service.get_list.assert_called_once()

@patch('routes.ship_routes.ship_service')
def test_get_ship_successful(mock_service):
    """ Should return 200 OK and an AllShipInfo obj"""
    mock_service.get_by_id.return_value = mocked_allShipInfo
    response = client.get(f"{base_url}/{ship_id}")
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()

@patch('routes.ship_routes.ship_service')
def test_get_ship_invalid_id(mock_service):
    """ Should return 422 Unprocessable Entity """
    ship_id = "1"
    response = client.get(f"{base_url}/{ship_id}")
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()

@patch('routes.ship_routes.ship_service')
def test_get_ship_isnone(mock_service):
    """ Should return 404 NotFoundError """
    mock_service.get_by_id.return_value = None
    response = client.get(f"{base_url}/{ship_id}")
    assert response.status_code == 404
    mock_service.get_by_id.assert_called_once()

@patch('routes.ship_routes.ship_service')
def test_get_ship_invalid_response(mock_service):
    """ Should raise ResponseValidationError """
    mock_service.get_by_id.return_value = [{"id": "1", "name": "Ship 1"}]
    with pytest.raises(ResponseValidationError):
        client.get(f"{base_url}/{ship_id}")
    mock_service.get_by_id.assert_called_once()

@patch('routes.ship_routes.ship_service')
def test_create_ship_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.post(base_url, json=mocked_shipCreationSchema)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.add.assert_not_called()

@patch('routes.ship_routes.ship_service')
def test_create_ship_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.post(base_url, json=mocked_shipCreationSchema)
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.add.assert_not_called()

@patch('routes.ship_routes.ship_service')
def test_create_ship_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK and a ShipCreationSchema obj """
    mock_service.add.return_value = mocked_shipCreationSchema
    response = client_mocked_session_user.post(base_url, json=mocked_shipCreationSchema)
    assert response.status_code == 200
    mock_service.add.assert_called_once()

@patch('routes.ship_routes.ship_service')
def test_create_ship_invalid_body(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_input = {
        "name_ship": "nave",
        "gradoconf": "tre"
    }
    response = client_mocked_session_user.post(base_url, json=mocked_input)
    assert response.status_code == 422
    mock_service.add.assert_not_called()

@patch('routes.ship_routes.ship_service')
def test_create_ship_empty_str(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_input = {
        "name_ship": " ",
        "gradoconf": "tre"
    }
    response = client_mocked_session_user.post(base_url, json=mocked_input)
    assert response.status_code == 422
    mock_service.add.assert_not_called()

@patch('routes.ship_routes.ship_service')
def test_create_ship_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.add.return_value = [{"id": "1", "name": "Ship 1"}]
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.post(base_url, json=mocked_shipCreationSchema)
    mock_service.add.assert_called_once()

@patch('routes.ship_routes.ship_service')
def test_update_ship_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.put(f"{base_url}/{ship_id}", json=mocked_shipUpdateSchema)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.ship_routes.ship_service')
def test_update_ship_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.put(f"{base_url}/{ship_id}", json=mocked_shipUpdateSchema)
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.ship_routes.ship_service')
def test_update_ship_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK and an AllShipInfo obj """
    mock_service.get_by_id.return_value = Ship()
    mock_service.put_update.return_value = mocked_allShipInfo
    response = client_mocked_session_user.put(f"{base_url}/{ship_id}", json=mocked_shipUpdateSchema)
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_called_once()

@patch('routes.ship_routes.ship_service')
def test_update_ship_invalid_id(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    ship_id = "1"
    response = client_mocked_session_user.put(f"{base_url}/{ship_id}", json=mocked_shipUpdateSchema)
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.ship_routes.ship_service')
def test_update_ship_invalid_body(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity"""
    mocked_input = {"name_ship": 123}
    response = client_mocked_session_user.put(f"{base_url}/{ship_id}", json=mocked_input)
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.ship_routes.ship_service')
def test_update_ship_empty_str(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity"""
    mocked_input = {"name_ship": ""}
    response = client_mocked_session_user.put(f"{base_url}/{ship_id}", json=mocked_input)
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.ship_routes.ship_service')
def test_update_ship_invalid_ship_response(mock_service, client_mocked_session_user):
    """ Should raise TypeError on get_by_id """
    mock_service.get_by_id.return_value = [{"id": "1", "name": "Ship 1"}]
    with pytest.raises(TypeError):
        client_mocked_session_user.put(f"{base_url}/{ship_id}", json=mocked_shipUpdateSchema)
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_not_called()

@patch('routes.ship_routes.ship_service')
def test_update_ship_isnone(mock_service, client_mocked_session_user):
    """ Should return 404 NotFoundError """
    mock_service.get_by_id.return_value = None
    response = client_mocked_session_user.put(f"{base_url}/{ship_id}", json=mocked_shipUpdateSchema)
    assert response.status_code == 404
    assert response.json()["detail"] == "Ship not found"
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_not_called()

@patch('routes.ship_routes.ship_service')
def test_update_ship_invalid_update_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError on put_update """
    mock_service.get_by_id.return_value = Ship()
    mock_service.put_update.return_value = [{"id": "1", "name": "Ship 1"}]
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.put(f"{base_url}/{ship_id}", json=mocked_shipUpdateSchema)
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_called_once()
 
@patch('routes.ship_routes.ship_service')
def test_delete_ship_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.delete(f"{base_url}/{ship_id}")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_by_id.assert_not_called()
    mock_service.deactivate.assert_not_called()

@patch('routes.ship_routes.ship_service')
def test_delete_ship_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.delete(f"{base_url}/{ship_id}")
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.get_by_id.assert_not_called()
    mock_service.deactivate.assert_not_called()

@patch('routes.ship_routes.ship_service')
def test_delete_ship_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK and an AllShipInfo obj """
    mock_service.get_by_id.return_value = Ship()
    mock_service.deactivate.return_value = mocked_allShipInfo
    response = client_mocked_session_user.delete(f"{base_url}/{ship_id}")
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_called_once()

@patch('routes.ship_routes.ship_service')
def test_delete_ship_invalid_id(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    ship_id = "1"
    response = client_mocked_session_user.delete(f"{base_url}/{ship_id}")
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.deactivate.assert_not_called()

@patch('routes.ship_routes.ship_service')
def test_delete_ship_invalid_ship_response(mock_service, client_mocked_session_user):
    """ Should raise TypeError on get_by_id """
    mock_service.get_by_id.return_value = [{"id": "1", "name": "Ship 1"}]
    with pytest.raises(TypeError):
        client_mocked_session_user.delete(f"{base_url}/{ship_id}")
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_not_called()

@patch('routes.ship_routes.ship_service')
def test_delete_ship_isnone(mock_service, client_mocked_session_user):
    """ Should return 404 NotFoundError """
    mock_service.get_by_id.return_value = None
    response = client_mocked_session_user.delete(f"{base_url}/{ship_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Ship not found"
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_not_called()

@patch('routes.ship_routes.ship_service')
def test_delete_ship_invalid_delete_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError on deactivate """
    mock_service.get_by_id.return_value = Ship()
    mock_service.deactivate.return_value = [{"id": "1", "name": "Ship 1"}]
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.delete(f"{base_url}/{ship_id}")
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_called_once()

@patch('routes.ship_routes.ship_service')
def test_filter_ship_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.post(f"{base_url}/filter", json=mocked_filters_input)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.filter_all.assert_not_called()

@patch('routes.ship_routes.ship_service')
def test_filter_ship_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.post(f"{base_url}/filter", json=mocked_filters_input)
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.filter_all.assert_not_called()

@patch('routes.ship_routes.ship_service')
def test_filter_ship_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK and a list of BaseShipSchema obj """
    mock_service.filter_all.return_value = [mocked_baseShipSchema]
    response = client_mocked_session_user.post(f"{base_url}/filter", json=mocked_filters_input)
    assert response.status_code == 200
    mock_service.filter_all.assert_called_once()

@patch('routes.ship_routes.ship_service')
def test_filter_ship_empty_list(mock_service, client_mocked_session_user):
    """ Should return 200 OK and an empty list """
    mock_service.filter_all.return_value = []
    response = client_mocked_session_user.post(f"{base_url}/filter", json=mocked_filters_input)
    assert response.status_code == 200
    mock_service.filter_all.assert_called_once()

@patch('routes.ship_routes.ship_service')
def test_filter_ship_invalid_body(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_input = {"order": True}
    response = client_mocked_session_user.post(f"{base_url}/filter", json=mocked_input)
    assert response.status_code == 422
    mock_service.filter_all.assert_not_called()

@patch('routes.ship_routes.ship_service')
def test_filter_ship_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.filter_all.return_value = [{"id": "1", "name": "Ship 1"}]
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.post(f"{base_url}/filter", json=mocked_filters_input)
    mock_service.filter_all.assert_called_once()
