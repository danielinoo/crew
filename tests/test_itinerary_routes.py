from unittest.mock import patch
from uuid import uuid4
from fastapi import FastAPI
from fastapi.exceptions import ResponseValidationError
from fastapi.testclient import TestClient
import pytest
from models.destination import Destination
from models.itinerary import Itinerary
from routes.list_routes import main_routers
from schema.all_schemas import AllItineraryInfo, BaseItinerarySchema, FilterInput, ItineraryReservations, ItineraryUpdateSchema, newItinerany

app = FastAPI()
app.include_router(main_routers)
client = TestClient(app)

base_url = "/api/v0/itinerary"

mocked_baseItinerarySchema = BaseItinerarySchema(
    id=uuid4(),
    name_itinerary="Mediterranean Escape",
    is_enabled=True
)

mocked_itineraryReservations = ItineraryReservations(
    itinerary_name="Mediterranean Escape",
    count_reservations=160
)

mocked_allItineraryInfo = AllItineraryInfo(
    id=uuid4(),
    name_itinerary="Mediterranean Escape",
    cruises=[],
    destinations=[]
)

mocked_newItinerary = newItinerany(
    name_itinerary="Mediterranean Escape"
)

mocked_itineraryUpdateSchema = ItineraryUpdateSchema(
    name_itinerary="Mediterranean Escape"
)

itinerary_id = uuid4()
destination_id = uuid4()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_itinerary_list_successful(mock_service):
    """ Should return 200 OK and a list of BaseItinerarySchema obj """
    mock_service.get_list.return_value = [mocked_baseItinerarySchema]
    response = client.get(base_url)
    assert response.status_code == 200
    mock_service.get_list.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_itinerary_list_empty(mock_service):
    """ Should return 200 OK and an empty list """
    mock_service.get_list.return_value = []
    response = client.get(base_url)
    assert response.status_code == 200
    mock_service.get_list.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_itinerary_invalid_response(mock_service):
    """ Should raise ResponseValidationError """
    mock_service.get_list.return_value = [mocked_itineraryReservations]
    with pytest.raises(ResponseValidationError):
        client.get(base_url)
    mock_service.get_list.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_itinerary_none_response(mock_service):
    """ Should raise ResponseValidationError """
    mock_service.get_list.return_value = None
    with pytest.raises(ResponseValidationError):
        client.get(base_url)
    mock_service.get_list.assert_called_once()
    
@patch('routes.itinerary_routes.itinerary_service')
def test_get_reservations_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.get(f"{base_url}/reservations")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_itinerary_reservation.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_reservations_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Fobridden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.get(f"{base_url}/reservations")
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.get_itinerary_reservation.assert_not_called()
    
@patch('routes.itinerary_routes.itinerary_service')
def test_get_reservations_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK and a list of ItineraryReservations obj """
    mock_service.get_itinerary_reservation.return_value = [mocked_itineraryReservations]
    response = client_mocked_session_user.get(f"{base_url}/reservations")
    assert response.status_code == 200
    mock_service.get_itinerary_reservation.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_reservations_empty_list(mock_service, client_mocked_session_user):
    """ Should return 200 OK and an empty list """
    mock_service.get_itinerary_reservation.return_value = []
    response = client_mocked_session_user.get(f"{base_url}/reservations")
    assert response.status_code == 200
    mock_service.get_itinerary_reservation.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_reservations_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.get_itinerary_reservation.return_value = [mocked_baseItinerarySchema]
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.get(f"{base_url}/reservations")
    mock_service.get_itinerary_reservation.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_reservations_none_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.get_itinerary_reservation.return_value = None
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.get(f"{base_url}/reservations")
    mock_service.get_itinerary_reservation.assert_called_once()
    
@patch('routes.itinerary_routes.itinerary_service')
def test_get_itinerary_successful(mock_service):
    """ Should return 200 OK and an AllItineraryInfo obj """
    mock_service.get_by_id.return_value = mocked_allItineraryInfo
    response = client.get(f"{base_url}/{itinerary_id}")
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_itinerary_invalid_id(mock_service):
    """ Should return 422 Unprocessable Entity """
    itinerary_id = "1"
    response = client.get(f"{base_url}/{itinerary_id}")
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_itinerary_isnone(mock_service):
    """ Should return 404 NotFoundError """
    mock_service.get_by_id.return_value = None
    response = client.get(f"{base_url}/{itinerary_id}")
    assert response.status_code == 404
    mock_service.get_by_id.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_itinerary_invalid_response(mock_service):
    """ Should raise ResponseValidationError """
    mock_service.get_by_id.return_value = mocked_itineraryReservations
    with pytest.raises(ResponseValidationError):
        client.get(f"{base_url}/{itinerary_id}")
    mock_service.get_by_id.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_create_itinerary_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.post(base_url, json=mocked_newItinerary.model_dump(mode="json"))
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.add.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_create_itinerary_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.post(base_url, json=mocked_newItinerary.model_dump(mode="json"))
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.add.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_create_itinerary_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK with a BaseItineraryInfo obj """
    mock_service.add.return_value = mocked_baseItinerarySchema
    response = client_mocked_session_user.post(base_url, json=mocked_newItinerary.model_dump(mode="json"))
    assert response.status_code == 200
    mock_service.add.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_createitinerary_invalid_body(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_input = {"name_itinerary": 3}
    response = client_mocked_session_user.post(base_url, json=mocked_input)
    assert response.status_code == 422
    mock_service.add.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_create_itinerary_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.add.return_value = mocked_allItineraryInfo
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.post(base_url, json=mocked_newItinerary.model_dump(mode="json"))
    mock_service.add.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_update_itinerary_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.put(f"{base_url}/{itinerary_id}", json=mocked_itineraryUpdateSchema.model_dump(mode="json"))
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.add.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_update_itinerary_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.put(f"{base_url}/{itinerary_id}", json=mocked_itineraryUpdateSchema.model_dump(mode="json"))
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.add.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_update_itinerary_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK """
    mock_service.get_by_id.return_value = Itinerary()
    mock_service.put_update.return_value = mocked_allItineraryInfo
    response = client_mocked_session_user.put(f"{base_url}/{itinerary_id}", json=mocked_itineraryUpdateSchema.model_dump(mode="json"))
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_update_itinerary_invalid_id(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    itinerary_id = "1"
    response = client_mocked_session_user.put(f"{base_url}/{itinerary_id}", json=mocked_itineraryUpdateSchema.model_dump(mode="json"))
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_update_itinerary_invalid_body(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_input = {"name_itinerary": 9}
    response = client_mocked_session_user.put(f"{base_url}/{itinerary_id}", json=mocked_input)
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_update_itinerary_invalid_itinerary_response(mock_service, client_mocked_session_user):
    """ Should raise TypeError on get_by_id """
    mock_service.get_by_id.return_value = [{"id": "1", "name": "Itinerary 1"}]
    with pytest.raises(TypeError):
        client_mocked_session_user.put(f"{base_url}/{itinerary_id}", json=mocked_itineraryUpdateSchema.model_dump(mode="json"))
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_update_itinerary_isnone(mock_service, client_mocked_session_user):
    """ Should return 404 NotFoundError """
    mock_service.get_by_id.return_value = None
    response = client_mocked_session_user.put(f"{base_url}/{itinerary_id}", json=mocked_itineraryUpdateSchema.model_dump(mode="json"))
    assert response.status_code == 404
    assert response.json()["detail"] == "Itinerary not found"
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_update_itinerary_invalid_updat_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError"""
    mock_service.get_by_id.return_value = Itinerary()
    mock_service.put_update.return_value = mocked_newItinerary
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.put(f"{base_url}/{itinerary_id}", json=mocked_itineraryUpdateSchema.model_dump(mode="json"))
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_called_once()
 
@patch('routes.itinerary_routes.itinerary_service')
def test_delete_itinerary_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.delete(f"{base_url}/{itinerary_id}")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_by_id.assert_not_called()
    mock_service.deactivate.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_delete_itinerary_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.delete(f"{base_url}/{itinerary_id}")
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.get_by_id.assert_not_called()
    mock_service.deactivate.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_delete_itinerary_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK and an AllItineraryInfo obj """
    mock_service.get_by_id.return_value = Itinerary()
    mock_service.deactivate.return_value = mocked_allItineraryInfo
    response = client_mocked_session_user.delete(f"{base_url}/{itinerary_id}")
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_delete_itinerary_invalid_id(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    itinerary_id = "1"
    response = client_mocked_session_user.delete(f"{base_url}/{itinerary_id}")
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.deactivate.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_delete_itinerary_invalid_itinerary_response(mock_service, client_mocked_session_user):
    """ Should raise TypeError on get_by_id """
    mock_service.get_by_id.return_value = mocked_allItineraryInfo
    with pytest.raises(TypeError):
        client_mocked_session_user.delete(f"{base_url}/{itinerary_id}")
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_delete_itinerary_isnone(mock_service, client_mocked_session_user):
    """ Should return 404 NotFoundError """
    mock_service.get_by_id.return_value = None
    response = client_mocked_session_user.delete(f"{base_url}/{itinerary_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Itinerary not found"
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_delete_itinerary_invalid_delete_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError on deactivate """
    mock_service.get_by_id.return_value = Itinerary()
    mock_service.deactivate.return_value = mocked_newItinerary
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.delete(f"{base_url}/{itinerary_id}")
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_called_once()

@patch('routes.itinerary_routes.destination_service')
@patch('routes.itinerary_routes.itinerary_service')
def test_add_destination_no_user(mock_itinerary_service, mock_destination_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.put(f"{base_url}/add_destination/{itinerary_id}?destination_id={destination_id}")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_itinerary_service.get_by_id.assert_not_called()
    mock_destination_service.get_by_id.assert_not_called()
    mock_itinerary_service.deactivate.assert_not_called()

@patch('routes.itinerary_routes.destination_service')
@patch('routes.itinerary_routes.itinerary_service')
def test_add_destination_unauthorized(mock_itinerary_service, mock_destination_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.put(f"{base_url}/add_destination/{itinerary_id}?destination_id={destination_id}")
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_itinerary_service.get_by_id.assert_not_called()
    mock_destination_service.get_by_id.assert_not_called()
    mock_itinerary_service.deactivate.assert_not_called()

@patch('routes.itinerary_routes.destination_service')
@patch('routes.itinerary_routes.itinerary_service')
def test_add_destination_successful(mock_itinerary_service, mock_destination_service, client_mocked_session_user):
    """ Should return 200 OK and an AllItineraryInfo obj """
    mock_itinerary_service.get_by_id.return_value = Itinerary()
    mock_destination_service.get_by_id.return_value = Destination()
    mock_itinerary_service.add_destination.return_value = mocked_allItineraryInfo
    response = client_mocked_session_user.put(f"{base_url}/add_destination/{itinerary_id}?destination_id={destination_id}")
    assert response.status_code == 200
    mock_itinerary_service.get_by_id.assert_called_once()
    mock_destination_service.get_by_id.assert_called_once()
    mock_itinerary_service.add_destination.assert_called_once()

@patch('routes.itinerary_routes.destination_service')
@patch('routes.itinerary_routes.itinerary_service')
def test_add_destination_invalid_itinerary_id(mock_itinerary_service, mock_destination_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    itinerary_id = "1"
    response = client_mocked_session_user.put(f"{base_url}/add_destination/{itinerary_id}?destination_id={destination_id}")
    assert response.status_code == 422
    mock_itinerary_service.get_by_id.assert_not_called()
    mock_destination_service.get_by_id.assert_not_called()
    mock_itinerary_service.deactivate.assert_not_called()

@patch('routes.itinerary_routes.destination_service')
@patch('routes.itinerary_routes.itinerary_service')
def test_add_destination_invalid_destination_id(mock_itinerary_service, mock_destination_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    destination_id = "1"
    response = client_mocked_session_user.put(f"{base_url}/add_destination/{itinerary_id}?destination_id={destination_id}")
    assert response.status_code == 422
    mock_itinerary_service.get_by_id.assert_not_called()
    mock_destination_service.get_by_id.assert_not_called()
    mock_itinerary_service.deactivate.assert_not_called()

@patch('routes.itinerary_routes.destination_service')
@patch('routes.itinerary_routes.itinerary_service')
def test_add_destination_itinerary_isnone(mock_itinerary_service, mock_destination_service, client_mocked_session_user):
    """ Should return 404 NotFoundError on itinerary = get_by_id """
    mock_itinerary_service.get_by_id.return_value = None
    response = client_mocked_session_user.put(f"{base_url}/add_destination/{itinerary_id}?destination_id={destination_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Itinerary not found"
    mock_itinerary_service.get_by_id.assert_called_once()
    mock_destination_service.get_by_id.assert_not_called()
    mock_itinerary_service.deactivate.assert_not_called()

@patch('routes.itinerary_routes.destination_service')
@patch('routes.itinerary_routes.itinerary_service')
def test_add_destination_isnone(mock_itinerary_service, mock_destination_service, client_mocked_session_user):
    """ Should return 404 NotFoundError on destination = get_by_id """
    mock_itinerary_service.get_by_id.return_value = Itinerary()
    mock_destination_service.get_by_id.return_value = None
    response = client_mocked_session_user.put(f"{base_url}/add_destination/{itinerary_id}?destination_id={destination_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Destination not found"
    mock_itinerary_service.get_by_id.assert_called_once()
    mock_destination_service.get_by_id.assert_called_once()
    mock_itinerary_service.deactivate.assert_not_called()

@patch('routes.itinerary_routes.destination_service')
@patch('routes.itinerary_routes.itinerary_service')
def test_add_destination_invalid_itinerary(mock_itinerary_service, mock_destination_service, client_mocked_session_user):
    """ Should raise TypeError on itinerary = get_by_id """
    mock_itinerary_service.get_by_id.return_value = mocked_allItineraryInfo
    with pytest.raises(TypeError):
        client_mocked_session_user.put(f"{base_url}/add_destination/{itinerary_id}?destination_id={destination_id}")
    mock_itinerary_service.get_by_id.assert_called_once()
    mock_destination_service.get_by_id.assert_not_called()
    mock_itinerary_service.deactivate.assert_not_called()

@patch('routes.itinerary_routes.destination_service')
@patch('routes.itinerary_routes.itinerary_service')
def test_add_destination_invalid_destination(mock_itinerary_service, mock_destination_service, client_mocked_session_user):
    """ Should raise TypeError on destination = get_by_id """
    mock_itinerary_service.get_by_id.return_value = Itinerary()
    mock_destination_service.get_by_id.return_value = mocked_allItineraryInfo
    with pytest.raises(TypeError):
        client_mocked_session_user.put(f"{base_url}/add_destination/{itinerary_id}?destination_id={destination_id}")
    mock_itinerary_service.get_by_id.assert_called_once()
    mock_destination_service.get_by_id.assert_called_once()
    mock_itinerary_service.deactivate.assert_not_called()

@patch('routes.itinerary_routes.destination_service')
@patch('routes.itinerary_routes.itinerary_service')
def test_add_destination_invalid_response(mock_itinerary_service, mock_destination_service, client_mocked_session_user):
    """ Should raise ResponseValidationError on add_destination """
    mock_itinerary_service.get_by_id.return_value = Itinerary()
    mock_destination_service.get_by_id.return_value = Destination()
    mock_itinerary_service.add_destination.return_value = mocked_baseItinerarySchema
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.put(f"{base_url}/add_destination/{itinerary_id}?destination_id={destination_id}")
    mock_itinerary_service.get_by_id.assert_called_once()
    mock_destination_service.get_by_id.assert_called_once()
    mock_itinerary_service.add_destination.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_filter_itinerary_successful(mock_service):
    """ Should return 200 OK and a list of BaseItinerarySchema obj """
    mocked_input = FilterInput(
        order="asc"
    )
    mock_service.filter_all.return_value = [mocked_baseItinerarySchema]
    response = client.post(f"{base_url}/filter", json=mocked_input.model_dump(mode="json"))
    assert response.status_code == 200
    mock_service.filter_all.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_filter_itinerary_empty_list(mock_service):
    """ Should return 200 OK and an empty list """
    mocked_input = FilterInput(
        order="asc"
    )
    mock_service.filter_all.return_value = []
    response = client.post(f"{base_url}/filter", json=mocked_input.model_dump(mode="json"))
    assert response.status_code == 200
    mock_service.filter_all.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_filter_itinerary_invalid_body(mock_service):
    """ Should return 422 Unprocessable Entity """
    mocked_input = {"order": 1}
    response = client.post(f"{base_url}/filter", json=mocked_input)
    assert response.status_code == 422
    mock_service.filter_all.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_filter_itinerary_invalid_response(mock_service):
    """ Should raise ResponseValidationError """
    mocked_input = FilterInput(order="asc")
    mock_service.filter_all.return_value = [{"id": "1", "name": "Itinerary 1"}]
    with pytest.raises(ResponseValidationError):
        client.post(f"{base_url}/filter", json=mocked_input.model_dump(mode="json"))
    mock_service.filter_all.assert_called_once()
