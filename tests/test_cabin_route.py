from unittest.mock import patch
from uuid import uuid4
from fastapi import FastAPI
from fastapi.exceptions import ResponseValidationError
from fastapi.testclient import TestClient
import pytest
from models.cabins import Cabin
from models.ship import Ship
from routes.list_routes import main_routers
from schema.all_schemas import CabinAllInfo, ListCabinShip

app = FastAPI()
app.include_router(main_routers)
client = TestClient(app)

base_url = "/api/v0/cabin"

mocked_cabinAllInfo = CabinAllInfo(
    id=uuid4(),
    num="12A4B",
    ship_id=uuid4(),
    type_cabin="singola",
    num_places=1,
    price=46.6,
    is_enabled=True
)

mocked_listCabinShip = ListCabinShip(
    ship_id=uuid4(),
    ship_name="Sea Explorer",
    cabins=[]
)

mocked_newCabinSchema = {
    "num": "12A4B",
    "ship_id": str(uuid4()),
    "type_cabin": "singola",
    "num_places": 1,
    "price": 46.6
}

cabin_id = uuid4()

ship_id = uuid4()

@patch('routes.cabin_route.cabin_service')
def test_get_cabin_successful(mock_service):
    """ Should return 200 OK and a CabinAllInfo obj """
    mock_service.get_by_id.return_value = mocked_cabinAllInfo
    response = client.get(f"{base_url}/{cabin_id}")
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()

@patch('routes.cabin_route.cabin_service')
def test_get_cabin_invalid_id(mock_service):
    """ Should return 422 Unprocessable Entity"""
    cabin_id = "1"
    response = client.get(f"{base_url}/{cabin_id}")
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()

@patch('routes.cabin_route.cabin_service')
def test_get_cabin_isnone(mock_service):
    """ Should return 404 NotFoundError """
    mock_service.get_by_id.return_value = None
    response = client.get(f"{base_url}/{cabin_id}")
    assert response.status_code == 404
    mock_service.get_by_id.assert_called_once()

@patch('routes.cabin_route.cabin_service')
def test_get_cabin_invalid_response(mock_service):
    """ Should raise ResponseValidationError """
    mock_service.get_by_id.return_value = [{"id": 1}]
    with pytest.raises(ResponseValidationError):
        client.get(f"{base_url}/{cabin_id}")
    mock_service.get_by_id.assert_called_once()

@patch('routes.cabin_route.ship_service')
@patch('routes.cabin_route.cabin_service')
def test_list_cabin_successful(mock_cabin_service, mock_ship_service):
    """ Should return 200 OK and a ListCabinShip obj """
    mock_ship_service.get_by_id.return_value = Ship()
    mock_cabin_service.get_list_cabin.return_value = mocked_listCabinShip
    response = client.get(f"{base_url}/ship/{ship_id}/cabins")
    assert response.status_code == 200
    mock_ship_service.get_by_id.assert_called_once()
    mock_cabin_service.get_list_cabin.assert_called_once()

@patch('routes.cabin_route.ship_service')
@patch('routes.cabin_route.cabin_service')
def test_list_cabin_invalid_id(mock_cabin_service, mock_ship_service):
    """ Should return 422 Unprocessable Entity """
    ship_id = "1"
    response = client.get(f"{base_url}/ship/{ship_id}/cabins")
    assert response.status_code == 422
    mock_ship_service.get_by_id.assert_not_called()
    mock_cabin_service.get_list_cabin.assert_not_called()

@patch('routes.cabin_route.ship_service')
@patch('routes.cabin_route.cabin_service')
def test_list_cabin_invalid_ship_response(mock_cabin_service, mock_ship_service):
    """ Should raise TypeError on get_by_id """
    mock_ship_service.get_by_id.return_value = [{"id": 1}]
    with pytest.raises(TypeError):
        client.get(f"{base_url}/ship/{ship_id}/cabins")
    mock_ship_service.get_by_id.assert_called_once()
    mock_cabin_service.get_list_cabin.assert_not_called()

@patch('routes.cabin_route.ship_service')
@patch('routes.cabin_route.cabin_service')
def test_list_cabin_ship_isnone(mock_cabin_service, mock_ship_service):
    """ Should return 404 NotFoundError on get_by_id """
    mock_ship_service.get_by_id.return_value = None
    response = client.get(f"{base_url}/ship/{ship_id}/cabins")
    assert response.status_code == 404
    mock_ship_service.get_by_id.assert_called_once()
    mock_cabin_service.get_list_cabin.assert_not_called()

@patch('routes.cabin_route.ship_service')
@patch('routes.cabin_route.cabin_service')
def test_list_cabin_invalid_response(mock_cabin_service, mock_ship_service):
    """ Should raise ResponseValidationError on get_list_cabin """
    mock_ship_service.get_by_id.return_value = Ship()
    mock_cabin_service.get_list_cabin.return_value =  [{"id": 1}]
    with pytest.raises(ResponseValidationError):
        client.get(f"{base_url}/ship/{ship_id}/cabins")
    mock_ship_service.get_by_id.assert_called_once()
    mock_cabin_service.get_list_cabin.assert_called_once()

@patch('routes.cabin_route.cabin_service')
def test_create_cabin_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.post(base_url, json=mocked_newCabinSchema)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.check_unique_constr.assert_not_called()
    mock_service.add.assert_not_called()

@patch('routes.cabin_route.cabin_service')
def test_create_cabin_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.post(base_url, json=mocked_newCabinSchema)
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.check_unique_constr.assert_not_called()
    mock_service.add.assert_not_called()

@patch('routes.cabin_route.cabin_service')
def test_create_cabin_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK """
    mock_service.check_unique_constr.return_value = False
    mock_service.add_cabin.return_value = mocked_cabinAllInfo
    response = client_mocked_session_user.post(base_url, json=mocked_newCabinSchema)
    assert response.status_code == 200
    mock_service.check_unique_constr.assert_called_once()
    mock_service.add_cabin.assert_called_once()

@patch('routes.cabin_route.cabin_service')
def test_create_cabin_invalid_input(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_input = {
        "num": 3,
        "ship_id": str(uuid4()),
        "type_cabin": "tripla",
        "num_plcaes": 3,
        "price": 83
    }
    response = client_mocked_session_user.post(base_url, json=mocked_input)
    assert response.status_code == 422
    mock_service.check_unique_constr.assert_not_called()
    mock_service.add_cabin.assert_not_called()

@patch('routes.cabin_route.cabin_service')
def test_create_cabin_empty_str(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_input = {
        "num": "",
        "ship_id": str(uuid4()),
        "type_cabin": "       ",
        "num_plcaes": 3,
        "price": 83
    }
    response = client_mocked_session_user.post(base_url, json=mocked_input)
    assert response.status_code == 422
    mock_service.check_unique_constr.assert_not_called()
    mock_service.add_cabin.assert_not_called()

@patch('routes.cabin_route.cabin_service')
def test_create_cabin_duplication_error(mock_service, client_mocked_session_user):
    """ Should return 409 DuplicatedError on check_unique_constr """
    mock_service.check_unique_constr.return_value = True
    response = client_mocked_session_user.post(base_url, json=mocked_newCabinSchema)
    assert response.status_code == 409
    assert response.json()["detail"] == "Cabin already exists"
    mock_service.check_unique_constr.assert_called_once()
    mock_service.add_cabin.assert_not_called()

@patch('routes.cabin_route.cabin_service')
def test_create_cabin_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.check_unique_constr.return_value = False
    mock_service.add_cabin.return_value = mocked_listCabinShip
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.post(base_url, json=mocked_newCabinSchema)
    mock_service.check_unique_constr.assert_called_once()
    mock_service.add_cabin.assert_called_once()

@patch('routes.cabin_route.cabin_service')
def test_delete_cabin_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.delete(f"{base_url}/{cabin_id}")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_by_id.assert_not_called()
    mock_service.deactivate.assert_not_called()

@patch('routes.cabin_route.cabin_service')
def test_delete_cabin_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.delete(f"{base_url}/{cabin_id}")
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.get_by_id.assert_not_called()
    mock_service.deactivate.assert_not_called()

@patch('routes.cabin_route.cabin_service')
def test_delete_cabin_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK """
    mock_service.get_by_id.return_value = Cabin()
    mock_service.deactivate.return_value = mocked_cabinAllInfo
    response = client_mocked_session_user.delete(f"{base_url}/{cabin_id}")
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_called_once()

@patch('routes.cabin_route.cabin_service')
def test_delete_cabin_invalid_id(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    cabin_id = "1"
    response = client_mocked_session_user.delete(f"{base_url}/{cabin_id}")
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.deactivate.assert_not_called()

@patch('routes.cabin_route.cabin_service')
def test_delete_cabin_isnone(mock_service, client_mocked_session_user):
    """ Should return 404 NotFoundError """
    mock_service.get_by_id.return_value = None
    response = client_mocked_session_user.delete(f"{base_url}/{cabin_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Cabin not found"    
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_not_called()

@patch('routes.cabin_route.cabin_service')
def test_delete_cabin_invalid_cabin_response(mock_service, client_mocked_session_user):
    """ Should raise TypeError """
    mock_service.get_by_id.return_value = mocked_cabinAllInfo
    with pytest.raises(TypeError):
        client_mocked_session_user.delete(f"{base_url}/{cabin_id}") 
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_not_called()

@patch('routes.cabin_route.cabin_service')
def test_delete_cabin_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.get_by_id.return_value = Cabin()
    mock_service.deactivate.return_value = mocked_newCabinSchema
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.delete(f"{base_url}/{cabin_id}")
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_called_once()

@patch('routes.cabin_route.cabin_service')
def test_update_cabin_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.put(f"{base_url}/{cabin_id}", json=mocked_newCabinSchema)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.cabin_route.cabin_service')
def test_update_cabin_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.put(f"{base_url}/{cabin_id}", json=mocked_newCabinSchema)
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.cabin_route.cabin_service')
def test_update_cabin_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK """
    mock_service.get_by_id.return_value = Cabin()
    mock_service.put_update.return_value = mocked_cabinAllInfo
    response = client_mocked_session_user.put(f"{base_url}/{cabin_id}", json=mocked_newCabinSchema)
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_called_once()
 
@patch('routes.cabin_route.cabin_service')
def test_update_cabin_invalid_id(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    cabin_id = "1"
    response = client_mocked_session_user.put(f"{base_url}/{cabin_id}", json=mocked_newCabinSchema)
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()
 
@patch('routes.cabin_route.cabin_service')
def test_update_cabin_invalid_body(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_input = {"num": 3,
                    "ship_id": str(uuid4()),
                    "type_cabin": "tripla",
                    "num_plcaes": 3,
                    "price": 83}
    response = client_mocked_session_user.put(f"{base_url}/{cabin_id}", json=mocked_input)
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.cabin_route.cabin_service')
def test_update_cabin_notfound(mock_service, client_mocked_session_user):
    """ Should return 404 NotFoundError with message Cabin not found """
    mock_service.get_by_id.return_value = None
    response = client_mocked_session_user.put(f"{base_url}/{cabin_id}", json=mocked_newCabinSchema)
    assert response.status_code == 404
    assert response.json()["detail"] == "Cabin not found"
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_not_called()
 
@patch('routes.cabin_route.cabin_service')
def test_update_cabin_typeError(mock_service, client_mocked_session_user):
    """ Should raise TypeError """
    mock_service.get_by_id.return_value = mocked_cabinAllInfo
    with pytest.raises(TypeError):
        client_mocked_session_user.put(f"{base_url}/{cabin_id}", json=mocked_newCabinSchema)
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_not_called()

@patch('routes.cabin_route.cabin_service')
def test_update_cabin_resp_validation(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.get_by_id.return_value = Cabin()
    mock_service.put_update.return_value = mocked_listCabinShip
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.put(f"{base_url}/{cabin_id}", json=mocked_newCabinSchema)
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_called_once()