from datetime import datetime
from unittest.mock import patch
from uuid import uuid4
from fastapi import FastAPI
from fastapi.exceptions import ResponseValidationError
from fastapi.testclient import TestClient
import pytest
from models.itinerary import Itinerary
from routes.list_routes import main_routers
from schema.all_schemas import AllItineraryInfo, BaseItinerarySchema, ItineraryLimitInfo, ItineraryReservations, ReservationsChart, SummaryItinerary

app = FastAPI()
app.include_router(main_routers)
client = TestClient(app)

base_url = "/api/v0/itinerary"

mocked_baseItinerarySchema = BaseItinerarySchema(
    id=uuid4(),
    created_at= datetime.now(),
    updated_at= datetime.now(),
    name_itinerary="Mediterranean Escape",
    is_enabled=True,
    destinations=[]
)

itineraryLimitInfo = ItineraryLimitInfo(
    id=uuid4(),
    name_itinerary="Mediterranean Escape",
)

mocked_itineraryReservations = ItineraryReservations(
    itinerary_name="Mediterranean Escape",
    count_reservations=160
)

reservations_chart = ReservationsChart(
    continent="Europe",
    itineraries=[mocked_itineraryReservations, mocked_itineraryReservations],
    tot_res=100
)

mocked_allItineraryInfo = AllItineraryInfo(
    id=uuid4(),
    created_at= datetime.now(),
    updated_at= datetime.now(),
    name_itinerary="Mediterranean Escape",
    cruises=[],
    destinations=[]
)

mock_summary = SummaryItinerary(
    id=uuid4(),
    name_itinerary="name",
    count_cruise=5,
    count_destination=12,
    is_enabled=True
)

mocked_filters_input = {"order": "asc"}

mocked_newItinerary = {"name_itinerary":"Mediterranean Escape"}

mocked_itineraryUpdateSchema = {"name_itinerary": "Mediterranean Escape"}

itinerary_id = uuid4()
destination_id = uuid4()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_itinerary_list_successful(mock_service):
    """ Should return 200 OK and a list of BaseItinerarySchema obj """
    mock_service.get_list_active.return_value = [itineraryLimitInfo]
    response = client.get(f"{base_url}/limitInfo")
    assert response.status_code == 200
    mock_service.get_list_active.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_itinerary_list_empty(mock_service):
    """ Should return 200 OK and an empty list """
    mock_service.get_list_active.return_value = []
    response = client.get(f"{base_url}/limitInfo")
    assert response.status_code == 200
    mock_service.get_list_active.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_itinerary_list_invalid_response(mock_service):
    """ Should raise ResponseValidationError """
    mock_service.get_list_active.return_value = [mocked_itineraryReservations]
    with pytest.raises(ResponseValidationError):
        client.get(f"{base_url}/limitInfo")
    mock_service.get_list_active.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_itinerary_list_none_response(mock_service):
    """ Should raise ResponseValidationError """
    mock_service.get_list_active.return_value = None
    with pytest.raises(ResponseValidationError):
        client.get(f"{base_url}/limitInfo")
    mock_service.get_list_active.assert_called_once()
    
@patch('routes.itinerary_routes.itinerary_service')
def test_get_reservations_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.get(f"{base_url}/reservations_chart")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_continents_reservations.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_reservations_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Fobridden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.get(f"{base_url}/reservations_chart")
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.get_continents_reservations.assert_not_called()
    
@patch('routes.itinerary_routes.itinerary_service')
def test_get_reservations_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK and a list of ItineraryReservations obj """
    mock_service.get_continents_reservations.return_value = [reservations_chart]
    response = client_mocked_session_user.get(f"{base_url}/reservations_chart")
    assert response.status_code == 200
    mock_service.get_continents_reservations.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_reservations_empty_list(mock_service, client_mocked_session_user):
    """ Should return 200 OK and an empty list """
    mock_service.get_continents_reservations.return_value = []
    response = client_mocked_session_user.get(f"{base_url}/reservations_chart")
    assert response.status_code == 200
    mock_service.get_continents_reservations.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_reservations_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.get_continents_reservations.return_value = [mocked_baseItinerarySchema]
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.get(f"{base_url}/reservations_chart")
    mock_service.get_continents_reservations.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_reservations_none_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.get_continents_reservations.return_value = None
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.get(f"{base_url}/reservations_chart")
    mock_service.get_continents_reservations.assert_called_once()
    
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
    response = client_mocked_session_user_error.post(base_url, json=mocked_newItinerary)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.add.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_create_itinerary_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.post(base_url, json=mocked_newItinerary)
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.add.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_create_itinerary_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK with a BaseItineraryInfo obj """
    mock_service.add.return_value = mocked_baseItinerarySchema
    response = client_mocked_session_user.post(base_url, json=mocked_newItinerary)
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
def test_createitinerary_empty_str(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_input = {"name_itinerary": ""}
    response = client_mocked_session_user.post(base_url, json=mocked_input)
    assert response.status_code == 422
    mock_service.add.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_create_itinerary_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.add.return_value = mocked_allItineraryInfo
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.post(base_url, json=mocked_newItinerary)
    mock_service.add.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_update_itinerary_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.put(f"{base_url}/{itinerary_id}", json=mocked_itineraryUpdateSchema)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.add.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_update_itinerary_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.put(f"{base_url}/{itinerary_id}", json=mocked_itineraryUpdateSchema)
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.add.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_update_itinerary_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK """
    mock_service.get_by_id.return_value = Itinerary()
    mock_service.put_update.return_value = mocked_allItineraryInfo
    response = client_mocked_session_user.put(f"{base_url}/{itinerary_id}", json=mocked_itineraryUpdateSchema)
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_update_itinerary_invalid_id(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    itinerary_id = "1"
    response = client_mocked_session_user.put(f"{base_url}/{itinerary_id}", json=mocked_itineraryUpdateSchema)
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
def test_update_itinerary_empty_str(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_input = {"name_itinerary": "   "}
    response = client_mocked_session_user.put(f"{base_url}/{itinerary_id}", json=mocked_input)
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.put_update.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_update_itinerary_invalid_itinerary_response(mock_service, client_mocked_session_user):
    """ Should raise TypeError on get_by_id """
    mock_service.get_by_id.return_value = [{"id": "1", "name": "Itinerary 1"}]
    with pytest.raises(TypeError):
        client_mocked_session_user.put(f"{base_url}/{itinerary_id}", json=mocked_itineraryUpdateSchema)
    mock_service.get_by_id.assert_called_once()
    mock_service.put_update.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_update_itinerary_isnone(mock_service, client_mocked_session_user):
    """ Should return 404 NotFoundError """
    mock_service.get_by_id.return_value = None
    response = client_mocked_session_user.put(f"{base_url}/{itinerary_id}", json=mocked_itineraryUpdateSchema)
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
        client_mocked_session_user.put(f"{base_url}/{itinerary_id}", json=mocked_itineraryUpdateSchema)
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

@patch('routes.itinerary_routes.itinerary_service')
def test_add_destination_no_user(mock_itinerary_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.put(f"{base_url}/add_destination/{itinerary_id}?destination_id={destination_id}")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_itinerary_service.deactivate.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_add_destination_unauthorized(mock_itinerary_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.put(f"{base_url}/add_destination/{itinerary_id}?destination_id={destination_id}")
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_itinerary_service.deactivate.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_add_destination_successful(mock_itinerary_service, client_mocked_session_user):
    """ Should return 200 OK and an AllItineraryInfo obj """
    mock_itinerary_service.add_destination.return_value = mocked_allItineraryInfo
    response = client_mocked_session_user.put(f"{base_url}/add_destination/{itinerary_id}?destination_id={destination_id}")
    assert response.status_code == 200
    mock_itinerary_service.add_destination.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_add_destination_invalid_itinerary_id(mock_itinerary_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    itinerary_id = "1"
    response = client_mocked_session_user.put(f"{base_url}/add_destination/{itinerary_id}?destination_id={destination_id}")
    assert response.status_code == 422
    mock_itinerary_service.deactivate.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_add_destination_invalid_destination_id(mock_itinerary_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    destination_id = "1"
    response = client_mocked_session_user.put(f"{base_url}/add_destination/{itinerary_id}?destination_id={destination_id}")
    assert response.status_code == 422
    mock_itinerary_service.deactivate.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_add_destination_invalid_response(mock_itinerary_service, client_mocked_session_user):
    """ Should raise ResponseValidationError on add_destination """
    mock_itinerary_service.add_destination.return_value = mocked_baseItinerarySchema
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.put(f"{base_url}/add_destination/{itinerary_id}?destination_id={destination_id}")
    mock_itinerary_service.add_destination.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_filter_itinerary_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.post(f"{base_url}/filter", json=mocked_filters_input)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.filter_all.assert_not_called()
   
@patch('routes.itinerary_routes.itinerary_service')
def test_filter_itinerary_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.post(f"{base_url}/filter", json=mocked_filters_input)
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.filter_all.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_filter_itinerary_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK and a list of BaseItinerarySchema obj """
    mock_service.filter_all.return_value = [mocked_baseItinerarySchema]
    response = client_mocked_session_user.post(f"{base_url}/filter", json=mocked_filters_input)
    assert response.status_code == 200
    mock_service.filter_all.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_filter_itinerary_empty_list(mock_service, client_mocked_session_user):
    """ Should return 200 OK and an empty list """
    mock_service.filter_all.return_value = []
    response = client_mocked_session_user.post(f"{base_url}/filter", json=mocked_filters_input)
    assert response.status_code == 200
    mock_service.filter_all.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_filter_itinerary_invalid_body(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_input = {"order": 1}
    response = client_mocked_session_user.post(f"{base_url}/filter", json=mocked_input)
    assert response.status_code == 422
    mock_service.filter_all.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_filter_itinerary_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.filter_all.return_value = [{"id": "1", "name": "Itinerary 1"}]
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.post(f"{base_url}/filter", json=mocked_filters_input)
    mock_service.filter_all.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_itinerary_list_with_destinations_successful(service):
    """ Should return 200 OK """
    service.get_all_itineraries.return_value = [mocked_baseItinerarySchema, mocked_baseItinerarySchema]
    response = client.get(base_url)
    assert response.status_code == 200
    service.get_all_itineraries.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_itinerary_list_with_destinations_empty_list(service):
    """ Should return 200 OK with empty list """
    service.get_all_itineraries.return_value = []
    response = client.get(base_url)
    assert response.status_code == 200
    service.get_all_itineraries.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_itinerary_list_with_destinations_invalid_response(service):
    """ Should raise ResponseValidationError """
    service.get_all_itineraries.return_value = [mocked_itineraryReservations]
    with pytest.raises(ResponseValidationError):
        client.get(base_url)
    service.get_all_itineraries.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_itinerary_summary_successful(service):
    """ Should return a 200 OK """
    service.get_summary.return_value = [mock_summary, mock_summary]
    response = client.get(f"{base_url}/summary")
    assert response.status_code == 200
    service.get_summary.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_itinerary_summary_empty_list(service):
    """ Should return 200 OK with empty list """
    service.get_summary.return_value = []
    response = client.get(f"{base_url}/summary")
    assert response.status_code == 200
    service.get_summary.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_get_itinerary_summary_invalid_response(service):
    """ Should raise ResponseValidationError """
    service.get_summary.return_value = [mocked_itineraryReservations]
    with pytest.raises(ResponseValidationError):
        client.get(f"{base_url}/summary")
    service.get_summary.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_remove_destination_no_user(service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.put(f"{base_url}/remove_destination/{itinerary_id}?destination_id={destination_id}")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    service.remove_destination.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_remove_destination_unauthorized(service, client_mocked_session_user_unauthorized):
    """ Should return 403 Fobridden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.put(f"{base_url}/remove_destination/{itinerary_id}?destination_id={destination_id}")
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    service.remove_destination.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_remove_destination_successful_true(service, client_mocked_session_user):
    """ Should return 200 OK when True """
    service.remove_destination.return_value = True
    response = client_mocked_session_user.put(f"{base_url}/remove_destination/{itinerary_id}?destination_id={destination_id}")
    assert response.status_code == 200
    service.remove_destination.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_remove_destination_successful_false(service, client_mocked_session_user):
    """ Should return 200 OK when False """
    service.remove_destination.return_value = False
    response = client_mocked_session_user.put(f"{base_url}/remove_destination/{itinerary_id}?destination_id={destination_id}")
    assert response.status_code == 200
    service.remove_destination.assert_called_once()

@patch('routes.itinerary_routes.itinerary_service')
def test_remove_destination_invalid_itiID(service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    itinerary_id = "string"
    response = client_mocked_session_user.put(f"{base_url}/remove_destination/{itinerary_id}?destination_id={destination_id}")
    assert response.status_code == 422
    service.remove_destination.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_remove_destination_invalid_destID(service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    destination_id = "string"
    response = client_mocked_session_user.put(f"{base_url}/remove_destination/{itinerary_id}?destination_id={destination_id}")
    assert response.status_code == 422
    service.remove_destination.assert_not_called()

@patch('routes.itinerary_routes.itinerary_service')
def test_remove_destination_invalid_response(service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    service.remove_destination.return_value = 1235
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.put(f"{base_url}/remove_destination/{itinerary_id}?destination_id={destination_id}")
    service.remove_destination.assert_called_once()