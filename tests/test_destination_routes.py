from unittest.mock import patch
from uuid import uuid4
from fastapi import FastAPI
from fastapi.exceptions import ResponseValidationError
from fastapi.testclient import TestClient
import pytest
from models.destination import Destination
from routes.list_routes import main_routers
from schema.all_schemas import AllDestinationInfo, BaseDestinationSchema, placeBase

app = FastAPI()
app.include_router(main_routers)
client = TestClient(app)

base_url = "/api/v0/destination"

mocked_baseDestinationSchema = BaseDestinationSchema(
    id=uuid4(),
    name_destination="Caraibi",
    continent="America",
    type_destination="Divertente",
    is_enabled=True
)

mocked_allDestinationInfo = AllDestinationInfo(
    id=uuid4(),
    name_destination="Caraibi",
    continent="America",
    type_destination="Divertente",
    is_enabled=True,
    img_url="string",
    places=[]
)

mock_placeBase = placeBase(
    id=uuid4(),
    name_place="name",
    is_enabled=True
)

mocked_creation = {
    "name_destination": "Caraibi",
    "continent": "America",
    "longitude": 10,
    "latitude": 10,
    "type_destination": "Divertente"}

mocked_filter = {"order": "asc"}

mocked_update = {
    "name_destination": "Caraibi",
    "continent": "America",
    "type_destination": "Divertente"}

destination_id = uuid4()

@patch('routes.destination_routes.destination_service')
def get_destination_list_successful(mock_service):
    """ Should return 200 OK """
    mock_service.get_list.return_value = [mocked_baseDestinationSchema]
    response = client.get(base_url)
    assert response.status_code == 200
    mock_service.get_list.assert_called_once()

@patch('routes.destination_routes.destination_service')
def get_destination_list_empty(mock_service):
    """ Should return 200 OK when returned list is empty """
    mock_service.get_list.return_value = []
    response = client.get(base_url)
    assert response.status_code == 200
    mock_service.get_list.assert_called_once()

@patch('routes.destination_routes.destination_service')
def get_destination_list_invalid_response(mock_service):
    """ Should raise a ResponseValidationError """
    mock_service.get_list.return_value = {"id": 1}
    with pytest.raises(ResponseValidationError):
        client.get(base_url)
    mock_service.get_list.assert_called_once()

@patch('routes.destination_routes.destination_service')
def get_destination_list_none_response(mock_service):
    """ Should raise a ResponseValidationError """
    mock_service.get_list.return_value = None
    with pytest.raises(ResponseValidationError):
        client.get(base_url)
    mock_service.get_list.assert_called_once()

@patch('routes.destination_routes.destination_service')
def test_get_destination_successful(mock_service):
    """ Should return 200 OK """
    mock_service.get_by_id.return_value = mocked_allDestinationInfo
    response = client.get(f"{base_url}/{destination_id}")
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()

@patch('routes.destination_routes.destination_service')
def test_get_destination_invalid_id(mock_service):
    """ Should return 422 Unprocessable Entity """
    destination_id = "1"
    response = client.get(f"{base_url}/{destination_id}")
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()

@patch('routes.destination_routes.destination_service')
def test_get_destination_isnone(mock_service):
    """ Should return 404 NotFoundError """
    mock_service.get_by_id.return_value = None
    response = client.get(f"{base_url}/{destination_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Destination not found"
    mock_service.get_by_id.assert_called_once()

@patch('routes.destination_routes.destination_service')
def test_get_destination_invalid_response(mock_service):
    """ Should raise ResponseValidationError """
    mock_service.get_by_id.return_value = {"id": 2}
    with pytest.raises(ResponseValidationError):
        client.get(f"{base_url}/{destination_id}")
    mock_service.get_by_id.assert_called_once()

@patch('routes.destination_routes.destination_service')
@patch('routes.destination_routes.place_service')
def test_get_list_places_successful(mock_place_service, mock_dest_service):
    """ Should return 200 OK """
    mock_dest_service.get_by_id.return_value = Destination()
    mock_place_service.list_places.return_value = [mock_placeBase, mock_placeBase]
    response = client.get(f"{base_url}/{destination_id}/places")
    assert response.status_code == 200
    mock_dest_service.get_by_id.assert_called_once()
    mock_place_service.list_places.assert_called_once()

@patch('routes.destination_routes.destination_service')
@patch('routes.destination_routes.place_service')
def test_get_list_places_invalid_id(mock_place_service, mock_dest_service):
    """ Should return 422 Unprocessable Entity """
    destination_id = "1"
    response = client.get(f"{base_url}/{destination_id}/places")
    assert response.status_code == 422
    mock_dest_service.get_by_id.assert_not_called()
    mock_place_service.list_places.assert_not_called()

@patch('routes.destination_routes.destination_service')
@patch('routes.destination_routes.place_service')
def test_get_list_places_invalid_destination(mock_place_service, mock_dest_service):
    """ Should raise TypeError on get_by_id """
    mock_dest_service.get_by_id.return_value = mocked_allDestinationInfo
    with pytest.raises(TypeError):
        client.get(f"{base_url}/{destination_id}/places")
    mock_dest_service.get_by_id.assert_called_once()
    mock_place_service.list_places.assert_not_called()

@patch('routes.destination_routes.destination_service')
@patch('routes.destination_routes.place_service')
def test_get_list_places_destination_isnone(mock_place_service, mock_dest_service):
    """ Should return 404 NotFoundError on get_by_id """
    mock_dest_service.get_by_id.return_value = None
    response = client.get(f"{base_url}/{destination_id}/places")
    assert response.status_code == 404
    assert response.json()["detail"] == "Destination not found"
    mock_dest_service.get_by_id.assert_called_once()
    mock_place_service.list_places.assert_not_called()

@patch('routes.destination_routes.destination_service')
@patch('routes.destination_routes.place_service')
def test_get_list_places_invalid_response(mock_place_service, mock_dest_service):
    """ Should raise ResponseValidationError """
    mock_dest_service.get_by_id.return_value = Destination()
    mock_place_service.list_places.return_value = mocked_baseDestinationSchema
    with pytest.raises(ResponseValidationError):
        client.get(f"{base_url}/{destination_id}/places")
    mock_dest_service.get_by_id.assert_called_once()
    mock_place_service.list_places.assert_called_once()

@patch('routes.destination_routes.destination_service')
@patch('routes.destination_routes.place_service')
def test_get_list_places_isnone(mock_place_service, mock_dest_service):
    """ Should raise NotFoundError """
    mock_dest_service.get_by_id.return_value = Destination()
    mock_place_service.list_places.return_value = None
    response = client.get(f"{base_url}/{destination_id}/places")
    assert response.status_code == 404
    assert response.json()["detail"] == "Places not found"
    mock_dest_service.get_by_id.assert_called_once()
    mock_place_service.list_places.assert_called_once()

@patch('routes.destination_routes.destination_service')
def test_create_destination_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.post(base_url, json=mocked_creation)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.add_dest.assert_not_called()

@patch('routes.destination_routes.destination_service')
def test_create_destination_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.post(base_url, json=mocked_creation)
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.add_dest.assert_not_called()

@patch('routes.destination_routes.destination_service')
def test_create_destination_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK """
    mock_service.add_dest.return_value = mocked_allDestinationInfo
    response = client_mocked_session_user.post(base_url, json=mocked_creation)
    assert response.status_code == 200
    mock_service.add_dest.assert_called_once()

@patch('routes.destination_routes.destination_service')
def test_create_destination_invalid_body(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_input = {
        "name": "nome",
        "continent": "nome",
        "type_destination": 1
    }
    response = client_mocked_session_user.post(base_url, json=mocked_input)
    assert response.status_code == 422
    mock_service.add_dest.assert_not_called()

@patch('routes.destination_routes.destination_service')
def test_create_destination_empty_str(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_input = {
        "name": " ",
        "continent": "     ",
        "type_destination": 1
    }
    response = client_mocked_session_user.post(base_url, json=mocked_input)
    assert response.status_code == 422
    mock_service.add_dest.assert_not_called()

@patch('routes.destination_routes.destination_service')
def test_create_destination_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.add_dest.return_value = {"id": 1}
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.post(base_url, json=mocked_creation)
    mock_service.add_dest.assert_called_once()

@patch('routes.destination_routes.destination_service')
def test_update_destination_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.put(f"{base_url}/{destination_id}", json=mocked_update)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()
 
@patch('routes.destination_routes.destination_service')
def test_update_destination_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.put(f"{base_url}/{destination_id}", json=mocked_update)
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.destination_routes.destination_service')
def test_update_destination_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK """
    mock_service.get_by_id.return_value = Destination()
    mock_service.put_update.return_value = mocked_allDestinationInfo
    response = client_mocked_session_user.put(f"{base_url}/{destination_id}", json=mocked_update)
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_called_once()

@patch('routes.destination_routes.destination_service')
def test_update_destination_invalid_id(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    destination_id = "1"
    response = client_mocked_session_user.put(f"{base_url}/{destination_id}", json=mocked_update)
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()
 
@patch('routes.destination_routes.destination_service')
def test_update_destination_invalid_body(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_input = {"name_destination": 3}
    response = client_mocked_session_user.put(f"{base_url}/{destination_id}", json=mocked_input)
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.destination_routes.destination_service')
def test_update_destination_empty_str(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_input = {"name_destination": "  "}
    response = client_mocked_session_user.put(f"{base_url}/{destination_id}", json=mocked_input)
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.destination_routes.destination_service')
def test_update_destination_invalid_destination(mock_service, client_mocked_session_user):
    """ Should raise TypeError on get_by_id """
    mock_service.get_by_id.return_value = {"id": 1}
    with pytest.raises(TypeError):
        client_mocked_session_user.put(f"{base_url}/{destination_id}", json=mocked_update)
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_not_called()

@patch('routes.destination_routes.destination_service')
def test_update_destination_isnone(mock_service, client_mocked_session_user):
    """ Should return 404 NotFoundError on get_by_id """
    mock_service.get_by_id.return_value = None
    response = client_mocked_session_user.put(f"{base_url}/{destination_id}", json=mocked_update)
    assert response.status_code == 404
    assert response.json()["detail"] == "Destination not found"
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_not_called()

@patch('routes.destination_routes.destination_service')
def test_update_destination_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.get_by_id.return_value = Destination()
    mock_service.put_update.return_value = {"id": 1}
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.put(f"{base_url}/{destination_id}", json=mocked_update)
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_called_once()

@patch('routes.destination_routes.destination_service')
def test_delete_destination_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.delete(f"{base_url}/{destination_id}")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_by_id.assert_not_called()
    mock_service.deactivate.assert_not_called()

@patch('routes.destination_routes.destination_service')
def test_delete_destination_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.delete(f"{base_url}/{destination_id}")
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.get_by_id.assert_not_called()
    mock_service.deactivate.assert_not_called()

@patch('routes.destination_routes.destination_service')
def test_delete_destination_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK """
    mock_service.get_by_id.return_value = Destination()
    mock_service.deactivate.return_value = mocked_allDestinationInfo
    response = client_mocked_session_user.delete(f"{base_url}/{destination_id}")
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_called_once()

@patch('routes.destination_routes.destination_service')
def test_delete_destination_invalid_id(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    destination_id = "1"
    response = client_mocked_session_user.delete(f"{base_url}/{destination_id}")
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.deactivate.assert_not_called()

@patch('routes.destination_routes.destination_service')
def test_delete_destination_invalid_destination(mock_service, client_mocked_session_user):
    """ Should raise TypeError on get_by_id """
    mock_service.get_by_id.return_value = mocked_allDestinationInfo
    with pytest.raises(TypeError):
        client_mocked_session_user.delete(f"{base_url}/{destination_id}")
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_not_called()

@patch('routes.destination_routes.destination_service')
def test_delete_destination_isnone(mock_service, client_mocked_session_user):
    """ Should return 404 NotFoundError """
    mock_service.get_by_id.return_value = None
    response = client_mocked_session_user.delete(f"{base_url}/{destination_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Destination not found"
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_not_called()

@patch('routes.destination_routes.destination_service')
def test_delete_destination_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.get_by_id.return_value = Destination()
    mock_service.deactivate.return_value = {"id": 1}
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.delete(f"{base_url}/{destination_id}")
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_called_once()

@patch('routes.destination_routes.destination_service')
def test_filter_destination_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.post(f"{base_url}/filter", json=mocked_filter)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.filter_all.assert_not_called()

@patch('routes.destination_routes.destination_service')
def test_filter_destination_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.post(f"{base_url}/filter", json=mocked_filter)
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.filter_all.assert_not_called()

@patch('routes.destination_routes.destination_service')
def test_filter_destination_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK """
    mock_service.filter_all.return_value = [mocked_baseDestinationSchema]
    response = client_mocked_session_user.post(f"{base_url}/filter", json=mocked_filter)
    assert response.status_code == 200
    mock_service.filter_all.assert_called_once()

@patch('routes.destination_routes.destination_service')
def test_filter_destination_empty_list(mock_service, client_mocked_session_user):
    """ Should return 200 OK when returned list is empty """
    mock_service.filter_all.return_value = []
    response = client_mocked_session_user.post(f"{base_url}/filter", json=mocked_filter)
    assert response.status_code == 200
    mock_service.filter_all.assert_called_once()

@patch('routes.destination_routes.destination_service')
def test_filter_destination_invalid_body(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_input = {"order": "string"}
    response = client_mocked_session_user.post(f"{base_url}/filter", json=mocked_input)
    assert response.status_code == 422
    mock_service.filter_all.assert_not_called()
  
@patch('routes.destination_routes.destination_service')
def test_filter_destination_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.filter_all.return_value = mock_placeBase
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.post(f"{base_url}/filter", json=mocked_filter)
    mock_service.filter_all.assert_called_once()
