from datetime import datetime
from unittest.mock import patch
from uuid import uuid4
from fastapi import FastAPI
from fastapi.exceptions import ResponseValidationError
from fastapi.testclient import TestClient
import pytest
from models.customer import Customer
from models.user import User
from routes.list_routes import main_routers
from schema.all_schemas import AllReservationInfo, BaseCruiseSchema, CustomerReservationInfo, TotalCustomerSchema

app = FastAPI()
app.include_router(main_routers)
client = TestClient(app)

base_url = "/api/v0/customers"

mocked_allReservationInfo = AllReservationInfo(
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
    price=600,
    status="Active"
)

mocked_customerReservationInfo = CustomerReservationInfo(
    customer_id=uuid4(),
    name_customer="David",
    reservation_id=uuid4(),
    name_cruise="Sunset Mediterranean",
    cruise_id=uuid4(),
    cabin_name="12AB",
    cabin_id=uuid4(),
    num_place=2,
    cancelled=False,
    cancelled_at=None
)

mocked_totalCustomerSchema = TotalCustomerSchema(
    id=uuid4(),
    email="david.brown@email.com",
    type_user="customer",
    name_customer="David",
    surname="Brown",
    date_birth=datetime(2025, 10, 8),
    address_customer="Via Lattea",
    is_enabled=True
)

customer_id = uuid4()

@patch("routes.customer_route.service_customer")
def test_get_logged_customer_reservations_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.get(f"{base_url}/reservations")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_by_id.assert_not_called()
    mock_service.get_reservations_list.assert_not_called()

@patch("routes.customer_route.service_customer")
def test_get_logged_customer_reservations_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK """
    mock_service.get_by_id.return_value = Customer()
    mock_service.get_reservations_list.return_value = [mocked_allReservationInfo]
    response = client_mocked_session_user.get(f"{base_url}/reservations")
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()
    mock_service.get_reservations_list.assert_called_once()

@patch("routes.customer_route.service_customer")
def test_get_logged_customer_reservations_empty_list(mock_service, client_mocked_session_user):
    """ Should return 200 OK when returned list is empty """
    mock_service.get_by_id.return_value = Customer()
    mock_service.get_reservations_list.return_value = []
    response = client_mocked_session_user.get(f"{base_url}/reservations")
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()
    mock_service.get_reservations_list.assert_called_once()

@patch("routes.customer_route.service_customer")
def test_get_logged_customer_reservations_customer_isnone(mock_service, client_mocked_session_user):
    """ Should return 404 NotFoundError """
    mock_service.get_by_id.return_value = None
    response = client_mocked_session_user.get(f"{base_url}/reservations")
    assert response.status_code == 404
    mock_service.get_by_id.assert_called_once()
    mock_service.get_reservations_list.assert_not_called()

@patch("routes.customer_route.service_customer")
def test_get_logged_customer_reservations_customer_invalid(mock_service, client_mocked_session_user):
    """ Should raise TypeError """
    mock_service.get_by_id.return_value = {"id": 3}
    with pytest.raises(TypeError):
        client_mocked_session_user.get(f"{base_url}/reservations")
    mock_service.get_by_id.assert_called_once()
    mock_service.get_reservations_list.assert_not_called()

@patch("routes.customer_route.service_customer")
def test_get_logged_customer_reservations_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.get_by_id.return_value = Customer()
    mock_service.get_reservations_list.return_value = {"id": 3}
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.get(f"{base_url}/reservations")
    mock_service.get_by_id.assert_called_once()
    mock_service.get_reservations_list.assert_called_once()

@patch("routes.customer_route.service_customer")
def test_get_reservations_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.get(f"{base_url}/{customer_id}/reservations")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_by_id.assert_not_called()
    mock_service.query_lite_res.assert_not_called()

@patch("routes.customer_route.service_customer")
def test_get_reservations_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.get(f"{base_url}/{customer_id}/reservations")
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.get_by_id.assert_not_called()
    mock_service.query_lite_res.assert_not_called()

@patch("routes.customer_route.service_customer")
def test_get_reservations_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK """
    mock_service.get_by_id.return_value = Customer()
    mock_service.query_lite_res.return_value = [mocked_customerReservationInfo]
    response = client_mocked_session_user.get(f"{base_url}/{customer_id}/reservations")
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()
    mock_service.query_lite_res.assert_called_once()
 
@patch("routes.customer_route.service_customer")
def test_get_reservations_empty_list(mock_service, client_mocked_session_user):
    """ Should return 200 OK when returned list is empty """
    mock_service.get_by_id.return_value = Customer()
    mock_service.query_lite_res.return_value = []
    response = client_mocked_session_user.get(f"{base_url}/{customer_id}/reservations")
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()
    mock_service.query_lite_res.assert_called_once()
 
@patch("routes.customer_route.service_customer")
def test_get_reservations_invalid_id(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    customer_id = "1"
    response = client_mocked_session_user.get(f"{base_url}/{customer_id}/reservations")
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.query_lite_res.assert_not_called()

@patch("routes.customer_route.service_customer")
def test_get_reservations_customer_isnone(mock_service, client_mocked_session_user):
    """ Should return 404 NotFoundError """
    mock_service.get_by_id.return_value = None
    response = client_mocked_session_user.get(f"{base_url}/{customer_id}/reservations")
    assert response.status_code == 404
    assert response.json()["detail"] == "Customer not found"
    mock_service.get_by_id.assert_called_once()
    mock_service.query_lite_res.assert_not_called()

@patch("routes.customer_route.service_customer")
def test_get_reservations_invalid_customer(mock_service, client_mocked_session_user):
    """ Should raise TypeError """
    mock_service.get_by_id.return_value = {"id": None}
    with pytest.raises(TypeError):
        client_mocked_session_user.get(f"{base_url}/{customer_id}/reservations")
    mock_service.get_by_id.assert_called_once()
    mock_service.query_lite_res.assert_not_called()

@patch("routes.customer_route.service_customer")
def test_get_reservations_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.get_by_id.return_value = Customer()
    mock_service.query_lite_res.return_value = mocked_allReservationInfo
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.get(f"{base_url}/{customer_id}/reservations")
    mock_service.get_by_id.assert_called_once()
    mock_service.query_lite_res.assert_called_once()
 
@patch("routes.customer_route.service_customer")
def test_get_customer_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.get(f"{base_url}/{customer_id}")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_by_id.assert_not_called()
    mock_service.get_customer_details.assert_not_called()

@patch("routes.customer_route.service_customer")
def test_get_customer_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.get(f"{base_url}/{customer_id}")
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.get_by_id.assert_not_called()   
    mock_service.get_customer_details.assert_not_called()

@patch("routes.customer_route.service_customer")
def test_get_customer_successful(mock_service, client_mocked_session_user_marketing):
    """ Should return 200 OK """
    mock_service.get_by_id.return_value = Customer()
    mock_service.get_customer_details.return_value = mocked_totalCustomerSchema
    response = client_mocked_session_user_marketing.get(f"{base_url}/{customer_id}")
    assert response.status_code == 200 
    mock_service.get_by_id.assert_called_once()   
    mock_service.get_customer_details.assert_called_once()

@patch("routes.customer_route.service_customer")
def test_get_customer_invalid_id(mock_service, client_mocked_session_user_marketing):
    """ Should return 422 Unprocessable Entity """
    customer_id = "1"
    response = client_mocked_session_user_marketing.get(f"{base_url}/{customer_id}")
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.get_customer_details.assert_not_called()

@patch("routes.customer_route.service_customer")
def test_get_customer_invalid_customer(mock_service, client_mocked_session_user_marketing):
    """ Should raise  TypeError on  get_by_id """
    mock_service.get_by_id.return_value = {"id": None}
    with pytest.raises(TypeError): 
        client_mocked_session_user_marketing.get(f"{base_url}/{customer_id}")
    mock_service.get_by_id.assert_called_once()   
    mock_service.get_customer_details.assert_not_called()  

@patch("routes.customer_route.service_customer")
def test_get_customer_isnone(mock_service, client_mocked_session_user_marketing):
    """ Should return 404 NotFoundError on get_by_id """
    mock_service.get_by_id.return_value = None
    response = client_mocked_session_user_marketing.get(f"{base_url}/{customer_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Customer not found"
    mock_service.get_by_id.assert_called_once()   
    mock_service.get_customer_details.assert_not_called()  

@patch("routes.customer_route.service_customer")
def test_get_customer_invalid_response(mock_service, client_mocked_session_user_marketing):
    """ Should raise ResponseValidationError """
    mock_service.get_by_id.return_value = Customer()
    mock_service.get_customer_details.return_value = mocked_allReservationInfo
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user_marketing.get(f"{base_url}/{customer_id}")
    mock_service.get_by_id.assert_called_once()   
    mock_service.get_customer_details.assert_called_once()