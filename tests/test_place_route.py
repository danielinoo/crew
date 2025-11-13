from unittest.mock import patch
from uuid import uuid4
from fastapi import FastAPI
from fastapi.exceptions import ResponseValidationError
from fastapi.testclient import TestClient
import pytest
from models.destination import Destination
from models.place import Place
from routes.list_routes import main_routers
from schema.all_schemas import placeBase, placeList

app = FastAPI()
app.include_router(main_routers)
client = TestClient(app)

base_url = "/api/v0/place"

place_id = uuid4()

mocked_updateSchema = {"name_place": "string"}

mocked_creationSchema = {"name_place": "string", "destination_id": str(uuid4())}

mocked_placeBase = placeBase(
    id=uuid4(),
    name_place="name",
    is_enabled=True
)

mock_placeList = placeList(
    id=uuid4(),
    name_place="name",
    is_enabled=True,
    destination_id=uuid4()
)

@patch('routes.place_route.place_service')
@patch('routes.place_route.des_service')
def test_create_place_no_user(mock_des_service, mock_place_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.post(base_url, json=mocked_creationSchema)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_des_service.get_by_id.assert_not_called()
    mock_place_service.add.assert_not_called()
 
@patch('routes.place_route.place_service')
@patch('routes.place_route.des_service')
def test_create_place_unauthorized(mock_des_service, mock_place_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.post(base_url, json=mocked_creationSchema)
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_des_service.get_by_id.assert_not_called()
    mock_place_service.add.assert_not_called()

@patch('routes.place_route.place_service')
@patch('routes.place_route.des_service')
def test_create_place_successful(mock_des_service, mock_place_service, client_mocked_session_user):
    """ Should return 200 OK """
    mock_des_service.get_by_id.return_value = Destination()
    mock_place_service.add.return_value = mocked_placeBase
    response = client_mocked_session_user.post(base_url, json=mocked_creationSchema)
    assert response.status_code == 200
    mock_des_service.get_by_id.assert_called_once()
    mock_place_service.add.assert_called_once()
    
@patch('routes.place_route.place_service')
@patch('routes.place_route.des_service')
def test_create_place_invalid_body(mock_des_service, mock_place_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    response = client_mocked_session_user.post(base_url, json=mocked_updateSchema)
    assert response.status_code == 422
    mock_des_service.get_by_id.assert_not_called()
    mock_place_service.add.assert_not_called()

@patch('routes.place_route.place_service')
@patch('routes.place_route.des_service')
def test_create_place_destination_isnone(mock_des_service, mock_place_service, client_mocked_session_user):
    """ Should return 404 NotFoundError on destination get_by_id """
    mock_des_service.get_by_id.return_value = None
    response = client_mocked_session_user.post(base_url, json=mocked_creationSchema)
    assert response.status_code == 404
    assert response.json()["detail"] == "Destination not found"
    mock_des_service.get_by_id.assert_called_once()
    mock_place_service.add.assert_not_called()

@patch('routes.place_route.place_service')
@patch('routes.place_route.des_service')
def test_create_place_invalid_destination(mock_des_service, mock_place_service, client_mocked_session_user):
    """ Should raise TypeError on destination get_by_id """
    mock_des_service.get_by_id.return_value = []
    with pytest.raises(TypeError):   
        client_mocked_session_user.post(base_url, json=mocked_creationSchema)
    mock_des_service.get_by_id.assert_called_once()
    mock_place_service.add.assert_not_called()

@patch('routes.place_route.place_service')
@patch('routes.place_route.des_service')
def test_create_place_invalid_response(mock_des_service, mock_place_service, client_mocked_session_user):
    """ Should raise ResponseValidationError on add """
    mock_des_service.get_by_id.return_value = Destination()
    mock_place_service.add.return_value = []
    with pytest.raises(ResponseValidationError):   
        client_mocked_session_user.post(base_url, json=mocked_creationSchema)
    mock_des_service.get_by_id.assert_called_once()
    mock_place_service.add.assert_called_once()

@patch('routes.place_route.place_service')
@patch('routes.place_route.des_service')
def test_create_place_empty_str(mock_des_service, mock_place_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_creationSchema["name_place"] = ""
    response = client_mocked_session_user.post(base_url, json=mocked_creationSchema)
    assert response.status_code == 422
    mock_des_service.get_by_id.assert_not_called()
    mock_place_service.add.assert_not_called()

@patch('routes.place_route.place_service')
def test_update_place_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.put(f"{base_url}/{place_id}", json=mocked_updateSchema)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()
 
@patch('routes.place_route.place_service')
def test_update_place_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.put(f"{base_url}/{place_id}", json=mocked_updateSchema)
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.place_route.place_service')
def test_update_place_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK """
    mock_service.get_by_id.return_value = Place()
    mock_service.put_update.return_value = mocked_placeBase
    response = client_mocked_session_user.put(f"{base_url}/{place_id}", json=mocked_updateSchema)
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_called_once()

@patch('routes.place_route.place_service')
def test_update_place_invalid_id(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    place_id = 123
    response = client_mocked_session_user.put(f"{base_url}/{place_id}", json=mocked_updateSchema)
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.place_route.place_service')
def test_update_place_invalid_body(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_updateSchema = {"name_place": 1}
    response = client_mocked_session_user.put(f"{base_url}/{place_id}", json=mocked_updateSchema)
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.place_route.place_service')
def test_update_place_empty_str(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_updateSchema = {"name_place": ""}
    response = client_mocked_session_user.put(f"{base_url}/{place_id}", json=mocked_updateSchema)
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.place_route.place_service')
def test_update_place_isnone(mock_service, client_mocked_session_user):
    """ Should return 404 NotFoundError with message "Place not found" """
    mock_service.get_by_id.return_value = None
    response = client_mocked_session_user.put(f"{base_url}/{place_id}", json=mocked_updateSchema)
    assert response.status_code == 404
    assert response.json()["detail"] == "Place not found"
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_not_called()

@patch('routes.place_route.place_service')
def test_update_place_typeError(mock_service, client_mocked_session_user):
    """ Should return 404 NotFoundError with message "Place not found" """
    mock_service.get_by_id.return_value = []
    with pytest.raises(TypeError):
        client_mocked_session_user.put(f"{base_url}/{place_id}", json=mocked_updateSchema)
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_not_called()

@patch('routes.place_route.place_service')
def test_update_place_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise a ResponseValidationError """
    invalid_place = [{"id": 2}]
    mock_service.get_by_id.return_value = Place()
    mock_service.put_update.return_value = invalid_place
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.put(f"{base_url}/{place_id}", json=mocked_updateSchema)
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_called_once()

@patch('routes.place_route.place_service')
def test_delete_place_no_user(mock_place_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.delete(f"{base_url}/{place_id}")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_place_service.get_by_id.assert_not_called()
    mock_place_service.deactivate.assert_not_called()
 
@patch('routes.place_route.place_service')
def test_delete_place_unauthorized(mock_place_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.delete(f"{base_url}/{place_id}")
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_place_service.get_by_id.assert_not_called()
    mock_place_service.deactivate.assert_not_called()

@patch('routes.place_route.place_service')
def test_delete_place_successful(mock_place_service, client_mocked_session_user):
    """ Should return 200 OK """
    mock_place_service.get_by_id.return_value = Place()
    mock_place_service.deactivate.return_value = mocked_placeBase
    response = client_mocked_session_user.delete(f"{base_url}/{place_id}")
    assert response.status_code == 200
    mock_place_service.get_by_id.assert_called_once()
    mock_place_service.deactivate.assert_called_once()

@patch('routes.place_route.place_service')
def test_delete_place_invalid_id(mock_place_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    response = client_mocked_session_user.delete(f"{base_url}/{123}")
    assert response.status_code == 422
    mock_place_service.get_by_id.assert_not_called()
    mock_place_service.deactivate.assert_not_called()

@patch('routes.place_route.place_service')
def test_delete_place_isnone(mock_service, client_mocked_session_user):
    """ Should return 404 NotFoundError with message "Place not found" """
    mock_service.get_by_id.return_value = None
    response = client_mocked_session_user.delete(f"{base_url}/{place_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Place not found"
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_not_called()

@patch('routes.place_route.place_service')
def test_delete_place_typeError(mock_service, client_mocked_session_user):
    """ Should return 404 NotFoundError with message "Place not found" """
    mock_service.get_by_id.return_value = []
    with pytest.raises(TypeError):
        client_mocked_session_user.delete(f"{base_url}/{place_id}")
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_not_called()

@patch('routes.place_route.place_service')
def test_delete_place_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.get_by_id.return_value = Place()
    mock_service.deactivate.return_value = [mocked_placeBase]
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.delete(f"{base_url}/{place_id}")
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_called_once()

@patch('routes.place_route.place_service')
def test_get_place_list_successful(service):
    """ Should return 200 OK """
    service.get_places.return_value = [mock_placeList, mock_placeList]
    response = client.get(base_url)
    assert response.status_code == 200
    service.get_places.assert_called_once()

@patch('routes.place_route.place_service')
def test_get_place_list_empty_list(service):
    """ Should return 200 OK with an empty list """
    service.get_places.return_value = []
    response = client.get(base_url)
    assert response.status_code == 200
    service.get_places.assert_called_once()

@patch('routes.place_route.place_service')
def test_get_place_list_invalid_response(service):
    """ Should raise ResponseValidationError """
    service.get_places.return_value = mocked_placeBase
    with pytest.raises(ResponseValidationError):
        client.get(base_url)
    service.get_places.assert_called_once()