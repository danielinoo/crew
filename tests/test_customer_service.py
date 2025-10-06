from datetime import datetime
from unittest.mock import MagicMock, create_autospec, patch
from uuid import uuid4
from fastapi import HTTPException
import pytest
from models.cabins import Cabin
from models.cruise import Cruise
from models.customer import Customer
from models.reservation import Reservation
from models.user import User
from schema.all_schemas import AllReservationInfo, CustomerReservationInfo, TotalCustomerSchema
from service.customer_service import CustomerService

mock_session = MagicMock()

customer_id = uuid4()

def create_mock_res_data():
    
    mock_cabin = create_autospec(Cabin, instance=True)
    mock_cabin.id = uuid4()
    mock_cabin.num = "A465BD"
    mock_cabin.ship_id = uuid4()
    mock_cabin.num_places = 1
    mock_cabin.type_cabin = "singola"
    mock_cabin.price = None
    mock_cabin.is_enabled = True

    mock_customer = create_autospec(Customer, instance=True)
    mock_customer.id = uuid4()
    mock_customer.name_customer = "David Brown"

    mock_cruise = create_autospec(Cruise, instance=True)
    mock_cruise.id = uuid4()
    mock_cruise.name_cruise = "Cruise name"

    mock_res = create_autospec(Reservation, instance=True)
    mock_res.id = uuid4()
    mock_res.cabins = [mock_cabin]
    mock_res.cancelled = False
    mock_res.cancelled_at = None
    mock_res.customer = mock_customer
    mock_res.cruise = mock_cruise

    return mock_res

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.ReservationRepository')
def test_query_lite_res_successful(mock_res_repo, mock_cust_repo, mock_get_session):
    """ Should return a list of CustomerReservationInfo objs """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cust_repo_instance = MagicMock()
    mock_cust_repo_instance.query_lite_res.return_value = [create_mock_res_data(), create_mock_res_data()]
    mock_cust_repo.return_value = mock_cust_repo_instance
    mock_res_repo_instance = MagicMock()
    mock_res_repo_instance.get_total_price.return_value = 100
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    result = service.query_lite_res(customer_id)
    assert isinstance(result, list)
    for elem in result: 
        assert isinstance(elem, CustomerReservationInfo)
    assert len(result) == 2
    mock_get_session.assert_called_once()
    mock_cust_repo_instance.query_lite_res.assert_called_once()
    assert mock_res_repo_instance.get_total_price.call_count == 2

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.ReservationRepository')
def test_query_lite_res_empty_list(mock_res_repo, mock_cust_repo, mock_get_session):
    """ Should return an empty list """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cust_repo_instance = MagicMock()
    mock_cust_repo_instance.query_lite_res.return_value = []
    mock_cust_repo.return_value = mock_cust_repo_instance
    mock_res_repo_instance = MagicMock()
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    result = service.query_lite_res(customer_id)
    assert isinstance(result, list)
    assert len(result) == 0
    mock_get_session.assert_called_once()
    mock_cust_repo_instance.query_lite_res.assert_called_once()
    mock_res_repo_instance.get_total_price.assert_not_called()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.ReservationRepository')
def test_query_lite_res_isnone(mock_res_repo, mock_cust_repo, mock_get_session):
    """ Should raise HTTPException 422 when query_lite_res is None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cust_repo_instance = MagicMock()
    mock_cust_repo_instance.query_lite_res.return_value = None
    mock_cust_repo.return_value = mock_cust_repo_instance
    mock_res_repo_instance = MagicMock()
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.query_lite_res(customer_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cust_repo_instance.query_lite_res.assert_called_once()
    mock_res_repo_instance.get_total_price.assert_not_called()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.ReservationRepository')
def test_query_lite_res_invalid_response(mock_res_repo, mock_cust_repo, mock_get_session):
    """ Should raise HTTPException 422 on model_validation when query_lite_res response is invalid """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cust_repo_instance = MagicMock()
    mock_cust_repo_instance.query_lite_res.return_value = {"id": 1}
    mock_cust_repo.return_value = mock_cust_repo_instance
    mock_res_repo_instance = MagicMock()
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.query_lite_res(customer_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cust_repo_instance.query_lite_res.assert_called_once()
    mock_res_repo_instance.get_total_price.assert_not_called()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.ReservationRepository')
def test_query_lite_res_invalid_reservation(mock_res_repo, mock_cust_repo, mock_get_session):
    """ Should raise HTTPException 422 when reservation obj in response list is invalid """
    mock_invalid_res = MagicMock()
    mock_invalid_res.id = uuid4()
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cust_repo_instance = MagicMock()
    mock_cust_repo_instance.query_lite_res.return_value = [mock_invalid_res, create_mock_res_data()]
    mock_cust_repo.return_value = mock_cust_repo_instance
    mock_res_repo_instance = MagicMock()
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.query_lite_res(customer_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cust_repo_instance.query_lite_res.assert_called_once()
    mock_res_repo_instance.get_total_price.assert_called_once()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.ReservationRepository')
def test_query_lite_res_price_isnone(mock_res_repo, mock_cust_repo, mock_get_session):
    """ Should raise HTTPException 422 when get_total_price is None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cust_repo_instance = MagicMock()
    mock_cust_repo_instance.query_lite_res.return_value = [create_mock_res_data(), create_mock_res_data()]
    mock_cust_repo.return_value = mock_cust_repo_instance
    mock_res_repo_instance = MagicMock()
    mock_res_repo_instance.get_total_price.return_value = None
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.query_lite_res(customer_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cust_repo_instance.query_lite_res.assert_called_once()
    mock_res_repo_instance.get_total_price.assert_called_once()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.ReservationRepository')
def test_query_lite_res_invalid_price(mock_res_repo, mock_cust_repo, mock_get_session):
    """ Should raise HTTPException 422 when get_total_price response is invalid """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cust_repo_instance = MagicMock()
    mock_cust_repo_instance.query_lite_res.return_value = [create_mock_res_data(), create_mock_res_data()]
    mock_cust_repo.return_value = mock_cust_repo_instance
    mock_res_repo_instance = MagicMock()
    mock_res_repo_instance.get_total_price.side_effect = "string"
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.query_lite_res(customer_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cust_repo_instance.query_lite_res.assert_called_once()
    mock_res_repo_instance.get_total_price.assert_called_once()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.ReservationRepository')
def test_query_lite_res_model_validation(mock_res_repo, mock_cust_repo, mock_get_session):
    """ Should raise HTTPException 422 on model_validation """
    res1 = create_mock_res_data()
    res1.id = "string"
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cust_repo_instance = MagicMock()
    mock_cust_repo_instance.query_lite_res.return_value = [res1, create_mock_res_data()]
    mock_cust_repo.return_value = mock_cust_repo_instance
    mock_res_repo_instance = MagicMock()
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.query_lite_res(customer_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cust_repo_instance.query_lite_res.assert_called_once()
    mock_res_repo_instance.get_total_price.assert_called_once()

def mock_allResInfo():

    mock_cruise = create_autospec(Cruise, instance=True)
    mock_cruise.id = uuid4()
    mock_cruise.name_cruise = "Sunset Mediterranean"
    mock_cruise.date_start = datetime(2025, 10, 1, 15, 0)
    mock_cruise.date_end = datetime(2025, 10, 8, 9, 0)
    mock_cruise.type_cruise = "Per famiglia"
    mock_cruise.img_url = "http://example.com/cruise.jpg"
    mock_cruise.is_enabled = True

    mock_res = create_autospec(Reservation, instance=True)
    mock_res.id = uuid4()
    mock_res.cruise = mock_cruise

    return mock_res

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.ReservationRepository')
def test_get_reservations_list_successful(mock_res_repo, mock_get_session):
    """ Should return a list of AllReservationInfo objs """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_res_repo_instance = MagicMock()
    mock_res_repo_instance.get_customer_reservations.return_value = [mock_allResInfo(), mock_allResInfo()]
    mock_res_repo_instance.get_total_price.return_value = 200
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    result = service.get_reservations_list(customer_id)
    assert isinstance(result, list)
    for elem in result: 
        assert isinstance(elem, AllReservationInfo)
    assert len(result) == 2
    mock_get_session.assert_called_once()
    mock_res_repo_instance.get_customer_reservations.assert_called_once()
    assert mock_res_repo_instance.get_total_price.call_count == 2

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.ReservationRepository')
def test_get_reservations_list_empty(mock_res_repo, mock_get_session):
    """ Should return an empty list """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_res_repo_instance = MagicMock()
    mock_res_repo_instance.get_customer_reservations.return_value = []
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    result = service.get_reservations_list(customer_id)
    assert isinstance(result, list)
    assert len(result) == 0
    mock_get_session.assert_called_once()
    mock_res_repo_instance.get_customer_reservations.assert_called_once()
    mock_res_repo_instance.get_total_price.assert_not_called()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.ReservationRepository')
def test_get_reservations_list_isnone(mock_res_repo, mock_get_session):
    """ Should raise HTTPException 422 when get_customer_reservations is None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_res_repo_instance = MagicMock()
    mock_res_repo_instance.get_customer_reservations.return_value = None
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.get_reservations_list(customer_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_res_repo_instance.get_customer_reservations.assert_called_once()
    mock_res_repo_instance.get_total_price.assert_not_called()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.ReservationRepository')
def test_get_reservations_list_invalid_response(mock_res_repo, mock_get_session):
    """ Should raise HTTPException 422 when get_customer_reservations response is invalid """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_res_repo_instance = MagicMock()
    mock_res_repo_instance.get_customer_reservations.return_value = {"id": 1}
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.get_reservations_list(customer_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_res_repo_instance.get_customer_reservations.assert_called_once()
    mock_res_repo_instance.get_total_price.assert_not_called()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.ReservationRepository')
def test_get_reservations_list_invalid_price(mock_res_repo, mock_get_session):
    """ Should raise HTTPException 422 when get_total_price response is invalid """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_res_repo_instance = MagicMock()
    mock_res_repo_instance.get_customer_reservations.return_value = [mock_allResInfo(), mock_allResInfo()]
    mock_res_repo_instance.get_total_price.return_value = "string"
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.get_reservations_list(customer_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_res_repo_instance.get_customer_reservations.assert_called_once()
    mock_res_repo_instance.get_total_price.assert_called_once()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.ReservationRepository')
def test_get_reservations_list_price_isnone(mock_res_repo, mock_get_session):
    """ Should raise HTTPException 422 when get_total_price is None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_res_repo_instance = MagicMock()
    mock_res_repo_instance.get_customer_reservations.return_value = [mock_allResInfo(), mock_allResInfo()]
    mock_res_repo_instance.get_total_price.return_value = None
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.get_reservations_list(customer_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_res_repo_instance.get_customer_reservations.assert_called_once()
    mock_res_repo_instance.get_total_price.assert_called_once()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.ReservationRepository')
def test_get_reservations_list_model_validation(mock_res_repo, mock_get_session):
    """ Should raise HTTPException 422 on model_validation """
    res1 = mock_allResInfo()
    res1.id = "string"
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_res_repo_instance = MagicMock()
    mock_res_repo_instance.get_customer_reservations.return_value = [res1, mock_allResInfo()]
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.get_reservations_list(customer_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_res_repo_instance.get_customer_reservations.assert_called_once()
    mock_res_repo_instance.get_total_price.assert_called_once()

mocked_user = create_autospec(User, instance=True)
mocked_user.id = uuid4()
mocked_user.email = "user@email.com"
mocked_user.password = "customer123"
mocked_user.type_user = "customer"

mocked_customer = create_autospec(Customer, instance=True)
mocked_customer.name_customer = "David"
mocked_customer.surname = "Brown"
mocked_customer.date_birth = datetime(2000, 10, 8, 0, 0)
mocked_customer.address_customer = "Address"
mocked_customer.is_enabled = True

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.user_repository')
def test_get_customer_details_successful(mock_user_repo, mock_customer_repo, mock_get_session):
    """ Should return a TotalCustomerSchema obj """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_user_repo.get_by_id.return_value = mocked_user
    mock_customer_repo_instance = MagicMock()
    mock_customer_repo_instance.get_by_id.return_value = mocked_customer
    mock_customer_repo.return_value = mock_customer_repo_instance
    service = CustomerService()
    result = service.get_customer_details(customer_id)
    assert isinstance(result, TotalCustomerSchema)
    mock_get_session.assert_called_once()
    mock_user_repo.get_by_id.assert_called_once()
    mock_customer_repo_instance.get_by_id.assert_called_once()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.user_repository')
def test_get_customer_details_user_isnone(mock_user_repo, mock_customer_repo, mock_get_session):
    """ Should raise HTTPException 422 when user = get_by_id is None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_user_repo.get_by_id.return_value = None
    mock_customer_repo_instance = MagicMock()
    mock_customer_repo.return_value = mock_customer_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.get_customer_details(customer_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_user_repo.get_by_id.assert_called_once()
    mock_customer_repo_instance.get_by_id.assert_not_called()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.user_repository')
def test_get_customer_details_customer_isnone(mock_user_repo, mock_customer_repo, mock_get_session):
    """ Should raise HTTPException 422 when user = get_by_id is None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_user_repo.get_by_id.return_value = mocked_user
    mock_customer_repo_instance = MagicMock()
    mock_customer_repo_instance.get_by_id.return_value = None
    mock_customer_repo.return_value = mock_customer_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.get_customer_details(customer_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_user_repo.get_by_id.assert_called_once()
    mock_customer_repo_instance.get_by_id.assert_called_once()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.user_repository')
def test_get_customer_details_model_validation(mock_user_repo, mock_customer_repo, mock_get_session):
    """ Should raise HTTPException 422 on model_validation """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_user_repo.get_by_id.return_value = mocked_user
    mock_customer_repo_instance = MagicMock()
    mocked_user.type_user = "cliente"
    mock_customer_repo_instance.get_by_id.return_value = mocked_customer
    mock_customer_repo.return_value = mock_customer_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.get_customer_details(customer_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_user_repo.get_by_id.assert_called_once()
    mock_customer_repo_instance.get_by_id.assert_called_once()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
def test_create_successful(mock_customer_repo, mock_get_session):
    """ Should return a Customer obj """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_customer_repo_instance = MagicMock()
    mock_customer_repo_instance.create.return_value = Customer()
    mock_customer_repo.return_value = mock_customer_repo_instance
    service = CustomerService()
    result = service.create(mocked_user.id, "name", "surname", "2025-10-06T09:54:44.611Z", "address")
    assert isinstance(result, Customer)
    mock_get_session.assert_called_once()
    mock_customer_repo_instance.create.assert_called_once()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
def test_create_typeError(mock_customer_repo, mock_get_session):
    """ Should raise HTTPException 422 when customer isNone """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_customer_repo_instance = MagicMock()
    mock_customer_repo_instance.create.return_value = None
    mock_customer_repo.return_value = mock_customer_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.create(mocked_user.id, "name", "surname", "2025-10-06T09:54:44.611Z", "address")
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_customer_repo_instance.create.assert_called_once()
