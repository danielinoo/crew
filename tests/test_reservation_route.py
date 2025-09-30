
from datetime import datetime
from unittest.mock import patch
from uuid import uuid4
from fastapi import FastAPI
from fastapi.exceptions import ResponseValidationError
from fastapi.testclient import TestClient
import pytest
from routes.list_routes import main_routers
from schema.all_schemas import BaseCruiseSchema, BaseShipSchema, FilterInput, ReservationDetailsSchema, ReservationSummarySchema


app = FastAPI()
app.include_router(main_routers)
client = TestClient(app)

base_url = "/api/v0/reservation"

mocked_reservationDetailsSchema = ReservationDetailsSchema(
    id=uuid4(),
    cruise=BaseCruiseSchema(
        id=uuid4(),
        name_cruise= "Sunset Mediterranean",
        date_start= datetime(2025, 10, 1, 15, 0),
        date_end= datetime(2025, 10, 8, 9, 0),
        type_cruise= "Per famiglia",
        img_url= "http://example.com/cruise.jpg",
        is_enabled= True
        ),
    price=570,
    status="Active",
    ship=BaseShipSchema(
        id=uuid4(),
        name_ship="Ocean Explorer",
        gradoconf="5",
        is_enabled=True
        ),
    itinerary_id=uuid4(),
    itinerary_name="Mediterranean Escape",
    cabins=[]
)

mocked_reservationSummarySchema = ReservationSummarySchema(
    cruise_id=uuid4(),
    customer_email="david.brown@email.com",
    customer_id=uuid4(),
    num_places=2,
    cruise_name="Sunset Mediterranean"
)

reservation_id = uuid4()

@patch('routes.reservation_route.service')
def test_get_reservation_summary_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.get(f"{base_url}/summary")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_reservation_summary.assert_not_called()

@patch('routes.reservation_route.service')
def test_get_reservation_summary_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.get(f"{base_url}/summary")
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.get_reservation_summary.assert_not_called()

@patch('routes.reservation_route.service')
def test_get_reservation_summary_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK """
    mock_service.get_reservation_summary.return_value = [mocked_reservationSummarySchema]
    response = client_mocked_session_user.get(f"{base_url}/summary")
    assert response.status_code == 200
    mock_service.get_reservation_summary.assert_called_once()

@patch('routes.reservation_route.service')
def test_get_reservation_summary_empty(mock_service, client_mocked_session_user):
    """ Should return 200 OK if returned list is empty """
    mock_service.get_reservation_summary.return_value = []
    response = client_mocked_session_user.get(f"{base_url}/summary")
    assert response.status_code == 200
    mock_service.get_reservation_summary.assert_called_once()

@patch('routes.reservation_route.service')
def test_get_reservation_summary_invalid_response(mock_service, client_mocked_session_user):
    """ Should return ResponseValidationError """
    mock_summary = [{"id": "1", "name": "Cruise 1"}]
    mock_service.get_reservation_summary.return_value = mock_summary
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.get(f"{base_url}/summary")
    mock_service.get_reservation_summary.assert_called_once()

@patch('routes.reservation_route.service')
def test_get_reservation_summary_none_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.get_reservation_summary.return_value = None
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.get(f"{base_url}/summary")
    mock_service.get_reservation_summary.assert_called_once()

@patch('routes.reservation_route.service')
def test_get_reservation_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.get(f"{base_url}/{reservation_id}")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_reservation_details.assert_not_called()

@patch('routes.reservation_route.service')
def test_get_reservation_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK and a ReservationDetailsSchema obj """
    mock_service.get_reservation_details.return_value = mocked_reservationDetailsSchema
    response = client_mocked_session_user.get(f"{base_url}/{reservation_id}")
    assert response.status_code == 200
    mock_service.get_reservation_details.assert_called_once()

@patch('routes.reservation_route.service')
def test_get_reservation_invalid_id(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    reservation_id = "1"
    response = client_mocked_session_user.get(f"{base_url}/{reservation_id}")
    assert response.status_code == 422
    mock_service.get_reservation_details.assert_not_called()

@patch('routes.reservation_route.service')
def test_get_reservation_isnone(mock_service, client_mocked_session_user):
    """ Should return 404 NotFoundError """
    mock_service.get_reservation_details.return_value = None
    response = client_mocked_session_user.get(f"{base_url}/{reservation_id}")
    assert response.status_code == 404
    mock_service.get_reservation_details.assert_called_once()

@patch('routes.reservation_route.service')
def test_get_reservation_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.get_reservation_details.return_value = [{"id": "1", "name": "Cruise 1"}]
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.get(f"{base_url}/{reservation_id}")
    mock_service.get_reservation_details.assert_called_once()

@patch('routes.reservation_route.service')
def test_search_reservations_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    mocked_input = FilterInput(
        order="asc"
    )
    response = client_mocked_session_user_error.post(f"{base_url}/summary/filter", json=mocked_input.model_dump(mode="json"))
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.filter_summary.assert_not_called()

@patch('routes.reservation_route.service')
def test_search_reservations_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    mocked_input = FilterInput(
        order="asc"
    )
    response = client_mocked_session_user_unauthorized.post(f"{base_url}/summary/filter", json=mocked_input.model_dump(mode="json"))
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.filter_summary.assert_not_called()

@patch('routes.reservation_route.service')
def test_search_reservations_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK """
    mocked_input = FilterInput(
        order="asc"
    )
    mock_service.filter_summary.return_value = [mocked_reservationSummarySchema]
    response = client_mocked_session_user.post(f"{base_url}/summary/filter", json=mocked_input.model_dump(mode="json"))
    assert response.status_code == 200
    mock_service.filter_summary.assert_called_once()

@patch('routes.reservation_route.service')
def test_search_reservations_empty(mock_service, client_mocked_session_user):
    """ Should return 200 OK if returned list is empty """
    mocked_input = FilterInput(
        order="asc"
    )
    mock_service.filter_summary.return_value = []
    response = client_mocked_session_user.post(f"{base_url}/summary/filter", json=mocked_input.model_dump(mode="json"))
    assert response.status_code == 200
    mock_service.filter_summary.assert_called_once()

@patch('routes.reservation_route.service')
def test_search_reservations_invalid_body(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_input = {"id": 2}
    response = client_mocked_session_user.post(f"{base_url}/summary/filter", json=mocked_input)
    assert response.status_code == 422
    mock_service.filter_summary.assert_not_called()

@patch('routes.reservation_route.service')
def test_search_reservations_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mocked_input = FilterInput(
        order="asc"
    )
    mock_service.filter_summary.return_value = mocked_reservationDetailsSchema
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.post(f"{base_url}/summary/filter", json=mocked_input.model_dump(mode="json"))
    mock_service.filter_summary.assert_called_once()
