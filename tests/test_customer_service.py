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
from schema.all_schemas import AllReservationInfo, LoggedCustomerDetails, TotalCustomerSchema
from service.customer_service import CustomerService

mock_session = MagicMock()

customer_id = uuid4()

def mock_allResInfo():

    mock_cruise = create_autospec(Cruise, instance=True)
    mock_cruise.id = uuid4()
    mock_cruise.name_cruise = "Sunset Mediterranean"
    mock_cruise.date_start = datetime(2025, 10, 1, 15, 0)
    mock_cruise.date_end = datetime(2025, 10, 8, 9, 0)
    mock_cruise.type_cruise = "Per famiglia"
    mock_cruise.img_url = "http://example.com/cruise.jpg"
    mock_cruise.is_enabled = True

    mock_cabin = create_autospec(Cabin, instance=True)
    mock_cabin.id = uuid4()
    mock_cabin.num = "A6F4F"
    mock_cabin.ship_id = uuid4()
    mock_cabin.type_cabin = "famigliare"
    mock_cabin.num_places = 4
    mock_cabin.is_enabled = True

    mock_res = create_autospec(Reservation, instance=True)
    mock_res.id = uuid4()
    mock_res.cruise = mock_cruise
    mock_res.cabins = [mock_cabin, mock_cabin]
    mock_res.cancelled = False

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
mocked_user.created_at = datetime(2020, 10, 8, 0, 0)

mocked_customer = create_autospec(Customer, instance=True)
mocked_customer.name_customer = "David"
mocked_customer.surname = "Brown"
mocked_customer.date_birth = datetime(2000, 10, 8, 0, 0)
mocked_customer.address_customer = "Address"
mocked_customer.is_enabled = True
mocked_customer.created_at = datetime(2021, 10, 8, 0, 0)
mocked_customer.updated_at = datetime(2021, 10, 8, 0, 0)

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.user_repository')
@patch('service.customer_service.ReservationRepository')
def test_get_logged_customer_details_successful(mock_res_repo, mock_user_repo, mock_customer_repo, mock_get_session):
    """ Should return a TotalCustomerSchema obj """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_user_repo.get_by_id.return_value = mocked_user
    mock_customer_repo_instance = MagicMock()
    mock_customer_repo_instance.get_by_id.return_value = mocked_customer
    mock_customer_repo.return_value = mock_customer_repo_instance
    mock_res_repo_instance = MagicMock()
    mock_res_repo_instance.logged_customer_res_count.return_value = 10
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    result = service.get_logged_customer_details(customer_id)
    assert isinstance(result, LoggedCustomerDetails)
    mock_get_session.assert_called_once()
    mock_user_repo.get_by_id.assert_called_once()
    mock_customer_repo_instance.get_by_id.assert_called_once()
    mock_res_repo_instance.logged_customer_res_count.assert_called_once()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.user_repository')
@patch('service.customer_service.ReservationRepository')
def test_get_logged_customer_details_user_isnone(mock_res_repo, mock_user_repo, mock_customer_repo, mock_get_session):
    """ Should raise HTTPException 422 when user = get_by_id is None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_user_repo.get_by_id.return_value = None
    mock_customer_repo_instance = MagicMock()
    mock_customer_repo.return_value = mock_customer_repo_instance
    mock_res_repo_instance = MagicMock()
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.get_logged_customer_details(customer_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_user_repo.get_by_id.assert_called_once()
    mock_customer_repo_instance.get_by_id.assert_not_called()
    mock_res_repo_instance.logged_customer_res_count.assert_not_called()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.user_repository')
@patch('service.customer_service.ReservationRepository')
def test_get_logged_customer_details_customer_isnone(mock_res_repo, mock_user_repo, mock_customer_repo, mock_get_session):
    """ Should raise HTTPException 422 when user = get_by_id is None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_user_repo.get_by_id.return_value = mocked_user
    mock_customer_repo_instance = MagicMock()
    mock_customer_repo_instance.get_by_id.return_value = None
    mock_customer_repo.return_value = mock_customer_repo_instance
    mock_res_repo_instance = MagicMock()
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.get_logged_customer_details(customer_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_user_repo.get_by_id.assert_called_once()
    mock_customer_repo_instance.get_by_id.assert_called_once()
    mock_res_repo_instance.logged_customer_res_count.assert_not_called()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.user_repository')
@patch('service.customer_service.ReservationRepository')
def test_get_logged_customer_details_model_validation(mock_res_repo, mock_user_repo, mock_customer_repo, mock_get_session):
    """ Should raise HTTPException 422 on model_validation """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_user_repo.get_by_id.return_value = mocked_user
    mock_customer_repo_instance = MagicMock()
    mock_customer_repo_instance.get_by_id.return_value = mocked_customer
    mock_customer_repo.return_value = mock_customer_repo_instance
    mock_res_repo_instance = MagicMock()
    mock_res_repo_instance.logged_customer_res_count.return_value = "dieci"
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.get_logged_customer_details(customer_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_user_repo.get_by_id.assert_called_once()
    mock_customer_repo_instance.get_by_id.assert_called_once()
    mock_res_repo_instance.logged_customer_res_count.assert_called_once()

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

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.user_repository')
@patch('service.customer_service.ReservationRepository')
def test_get_customer_with_reservations_successful(mock_res_repo, mock_user_repo, mock_customer_repo, mock_get_session):
    """ Should return a TotalCustomerSchema obj """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_user_repo.get_by_id.return_value = mocked_user
    mock_customer_repo_instance = MagicMock()
    mock_customer_repo_instance.get_by_id.return_value = mocked_customer
    mock_customer_repo_instance.query_lite_res.return_value = [mock_allResInfo(), mock_allResInfo()]
    mock_customer_repo.return_value = mock_customer_repo_instance
    mock_res_repo_instance = MagicMock()
    mock_res_repo_instance.get_cabin_price.return_value = 234
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    result = service.get_customer_with_reservations(customer_id)
    assert isinstance(result, TotalCustomerSchema)
    assert len(result.reservations) == 2
    assert len(result.reservations[0].cabins) == 2
    mock_get_session.assert_called_once()
    mock_user_repo.get_by_id.assert_called_once()
    mock_customer_repo_instance.get_by_id.assert_called_once()
    mock_customer_repo_instance.query_lite_res.assert_called_once()
    assert mock_res_repo_instance.get_cabin_price.call_count == 4

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.user_repository')
@patch('service.customer_service.ReservationRepository')
def test_get_customer_with_reservations_user_isnone(mock_res_repo, mock_user_repo, mock_customer_repo, mock_get_session):
    """ Should raise HTTPException 422 on user get_by_id """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_user_repo.get_by_id.return_value = None
    mock_customer_repo_instance = MagicMock()
    mock_customer_repo.return_value = mock_customer_repo_instance
    mock_res_repo_instance = MagicMock()
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.get_customer_with_reservations(customer_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_user_repo.get_by_id.assert_called_once()
    mock_customer_repo_instance.get_by_id.assert_not_called()
    mock_customer_repo_instance.query_lite_res.assert_not_called()
    mock_res_repo_instance.get_cabin_price.assert_not_called()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.user_repository')
@patch('service.customer_service.ReservationRepository')
def test_get_customer_with_reservations_customer_isnone(mock_res_repo, mock_user_repo, mock_customer_repo, mock_get_session):
    """ Should raise HTTPException 422 on customer get_by_id """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_user_repo.get_by_id.return_value = mocked_user
    mock_customer_repo_instance = MagicMock()
    mock_customer_repo_instance.get_by_id.return_value = None
    mock_customer_repo.return_value = mock_customer_repo_instance
    mock_res_repo_instance = MagicMock()
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.get_customer_with_reservations(customer_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_user_repo.get_by_id.assert_called_once()
    mock_customer_repo_instance.get_by_id.assert_called_once()
    mock_customer_repo_instance.query_lite_res.assert_not_called()
    mock_res_repo_instance.get_cabin_price.assert_not_called()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.user_repository')
@patch('service.customer_service.ReservationRepository')
def test_get_customer_with_reservations_model_validation(mock_res_repo, mock_user_repo, mock_customer_repo, mock_get_session):
    """ Should raise HTTPException 422 on model_validate """
    mocked_user.email = 123
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_user_repo.get_by_id.return_value = mocked_user
    mock_customer_repo_instance = MagicMock()
    mock_customer_repo_instance.get_by_id.return_value = mocked_customer
    mock_customer_repo_instance.query_lite_res.return_value = [mock_allResInfo(), mock_allResInfo()]
    mock_customer_repo.return_value = mock_customer_repo_instance
    mock_res_repo_instance = MagicMock()
    mock_res_repo_instance.get_cabin_price.return_value = 234
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.get_customer_with_reservations(customer_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_user_repo.get_by_id.assert_called_once()
    mock_customer_repo_instance.get_by_id.assert_called_once()
    mock_customer_repo_instance.query_lite_res.assert_called_once()
    assert mock_res_repo_instance.get_cabin_price.call_count == 4

updated_data = MagicMock()
updated_data.name_customer = "name"
updated_data.surname = "surname"
updated_data.date_birth = datetime.now()
updated_data.address_customer = "address"

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.user_repository')
@patch('service.customer_service.ReservationRepository')
def test_put_update_successful(mock_res_repo, mock_user_repo, mock_customer_repo, mock_get_session):
    """ Should return a LoggedCustomerDetails obj """
    mocked_user.email = "email@email.com"
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_user_repo.get_by_id.return_value = mocked_user
    mock_customer_repo_instance = MagicMock()
    mock_customer_repo_instance.update.return_value = mocked_customer
    mock_customer_repo.return_value = mock_customer_repo_instance
    mock_res_repo_instance = MagicMock()
    mock_res_repo_instance.logged_customer_res_count.return_value = 23
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    result = service.put_update(customer_id, updated_data)
    assert isinstance(result, LoggedCustomerDetails)
    mock_get_session.assert_called_once()
    mock_user_repo.get_by_id.assert_called_once()
    mock_customer_repo_instance.update.assert_called_once()
    mock_res_repo_instance.logged_customer_res_count.assert_called_once()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.user_repository')
@patch('service.customer_service.ReservationRepository')
def test_put_update_user_isnone(mock_res_repo, mock_user_repo, mock_customer_repo, mock_get_session):
    """ Should raise HTTPException 422 on user get_by_id"""
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_user_repo.get_by_id.return_value = None
    mock_customer_repo_instance = MagicMock()
    mock_customer_repo.return_value = mock_customer_repo_instance
    mock_res_repo_instance = MagicMock()
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.put_update(customer_id, updated_data)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_user_repo.get_by_id.assert_called_once()
    mock_customer_repo_instance.update.assert_not_called()
    mock_res_repo_instance.logged_customer_res_count.assert_not_called()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.user_repository')
@patch('service.customer_service.ReservationRepository')
def test_put_update_customer_isnone(mock_res_repo, mock_user_repo, mock_customer_repo, mock_get_session):
    """ Should raise HTTPException 422 on customer update """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_user_repo.get_by_id.return_value = mocked_user
    mock_customer_repo_instance = MagicMock()
    mock_customer_repo_instance.update.return_value = None
    mock_customer_repo.return_value = mock_customer_repo_instance
    mock_res_repo_instance = MagicMock()
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.put_update(customer_id, updated_data)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_user_repo.get_by_id.assert_called_once()
    mock_customer_repo_instance.update.assert_called_once()
    mock_res_repo_instance.logged_customer_res_count.assert_not_called()

@patch('service.customer_service.db_manager.get_session')
@patch('service.customer_service.CustomerRepository')
@patch('service.customer_service.user_repository')
@patch('service.customer_service.ReservationRepository')
def test_put_update_model_validation(mock_res_repo, mock_user_repo, mock_customer_repo, mock_get_session):
    """ Should raise HTTPException 422 on model_validate """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_user_repo.get_by_id.return_value = mocked_user
    mock_customer_repo_instance = MagicMock()
    mock_customer_repo_instance.update.return_value = mocked_customer
    mock_customer_repo.return_value = mock_customer_repo_instance
    mock_res_repo_instance = MagicMock()
    mock_res_repo_instance.logged_customer_res_count.return_value = "dodici"
    mock_res_repo.return_value = mock_res_repo_instance
    service = CustomerService()
    with pytest.raises(HTTPException) as expt:
        service.put_update(customer_id, updated_data)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_user_repo.get_by_id.assert_called_once()
    mock_customer_repo_instance.update.assert_called_once()
    mock_res_repo_instance.logged_customer_res_count.assert_called_once()