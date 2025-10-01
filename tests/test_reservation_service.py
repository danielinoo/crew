from datetime import datetime
from unittest.mock import MagicMock, create_autospec, patch
from uuid import uuid4
from fastapi import HTTPException
import pytest
from models.cabins import Cabin
from models.cruise import Cruise
from models.itinerary import Itinerary
from models.reservation import Reservation
from models.ship import Ship
from schema.all_schemas import FilterInput, ReservationDetailsSchema, ReservationSummarySchema
from service.reservation_service import ReservationService

mock_session = MagicMock()

ship = create_autospec(Ship, instance=True)
ship.id = uuid4()
ship.name_ship = "name"
ship.gradoconf = "1"
ship.is_enabled = True

itinerary = create_autospec(Itinerary, instance=True)
itinerary.id = uuid4()
itinerary.name_itinerary = "name"

cruise = create_autospec(Cruise, instance=True)
cruise.id = uuid4()
cruise.name_cruise = "name"
cruise.date_start = datetime(2025, 10, 1, 15, 0)
cruise.date_end = datetime(2025, 10, 8, 9, 0)
cruise.type_cruise = "Per famiglia"
cruise.img_url = "http://example.com/cruise.jpg"
cruise.is_enabled = True
cruise.ship = ship
cruise.itinerary = itinerary

cabin = create_autospec(Cabin, instance=True)
cabin.num_places = 3

summary = create_autospec(Reservation, instance=True)
summary.customer_id = uuid4()
summary.cruise = cruise
summary.cabins = [cabin, cabin]

@patch('service.reservation_service.db_manager.get_session')
@patch('service.reservation_service.reservation_repo')
@patch('service.reservation_service.UserRepository')
def test_get_reservation_summary_successful(mock_user_repo, mock_res_repo, mock_get_session):
    """ Should return a list of ReservationSummarySchema objs """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_res_repo.get_reservation_summary.return_value = [summary, summary]
    mock_user_repo_instance = MagicMock()
    mock_user_repo_instance.get_email.return_value = "david@email.com"
    mock_user_repo.return_value = mock_user_repo_instance
    service = ReservationService()
    result = service.get_reservation_summary()
    assert isinstance(result, list)
    for elem in result:    
        assert isinstance(elem, ReservationSummarySchema)
        assert elem.num_places == 6
    assert len(result) == 2
    mock_get_session.assert_called_once()
    mock_res_repo.get_reservation_summary.assert_called_once()
    assert mock_user_repo_instance.get_email.call_count == 2

@patch('service.reservation_service.db_manager.get_session')
@patch('service.reservation_service.reservation_repo')
@patch('service.reservation_service.UserRepository')
def test_get_reservation_summary_empty_list(mock_user_repo, mock_res_repo, mock_get_session):
    """ Should return an empty list """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_res_repo.get_reservation_summary.return_value = []
    mock_user_repo_instance = MagicMock()
    mock_user_repo.return_value = mock_user_repo_instance
    service = ReservationService()
    result = service.get_reservation_summary()
    assert isinstance(result, list)
    assert len(result) == 0
    mock_get_session.assert_called_once()
    mock_res_repo.get_reservation_summary.assert_called_once()
    mock_user_repo_instance.get_email.assert_not_called()

@patch('service.reservation_service.db_manager.get_session')
@patch('service.reservation_service.reservation_repo')
@patch('service.reservation_service.UserRepository')
def test_get_reservation_summary_isnone(mock_user_repo, mock_res_repo, mock_get_session):
    """ Should raise HTTPException 422 when reservations is None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_res_repo.get_reservation_summary.return_value = None
    mock_user_repo_instance = MagicMock()
    mock_user_repo.return_value = mock_user_repo_instance
    service = ReservationService()
    with pytest.raises(HTTPException) as expt:
        service.get_reservation_summary()
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_res_repo.get_reservation_summary.assert_called_once()
    mock_user_repo_instance.get_email.assert_not_called()

@patch('service.reservation_service.db_manager.get_session')
@patch('service.reservation_service.reservation_repo')
@patch('service.reservation_service.UserRepository')
def test_get_reservation_summary_email_isnone(mock_user_repo, mock_res_repo, mock_get_session):
    """ Should raise HTTPException 422 when email is None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_res_repo.get_reservation_summary.return_value = [summary, summary]
    mock_user_repo_instance = MagicMock()
    mock_user_repo_instance.get_email.return_value = None
    mock_user_repo.return_value = mock_user_repo_instance
    service = ReservationService()
    with pytest.raises(HTTPException) as expt:
        service.get_reservation_summary()
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_res_repo.get_reservation_summary.assert_called_once()
    mock_user_repo_instance.get_email.assert_called_once()

@patch('service.reservation_service.db_manager.get_session')
@patch('service.reservation_service.reservation_repo')
@patch('service.reservation_service.UserRepository')
def test_get_reservation_summary_model_validation(mock_user_repo, mock_res_repo, mock_get_session):
    """ Should raise HTTPException 422 on model_validation when email is invalid """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_res_repo.get_reservation_summary.return_value = [summary, summary]
    mock_user_repo_instance = MagicMock()
    mock_user_repo_instance.get_email.return_value = 123
    mock_user_repo.return_value = mock_user_repo_instance
    service = ReservationService()
    with pytest.raises(HTTPException) as expt:
        service.get_reservation_summary()
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_res_repo.get_reservation_summary.assert_called_once()
    mock_user_repo_instance.get_email.assert_called_once()

reservation_id = uuid4()

base_cabin = create_autospec(Cabin, instance=True)
base_cabin.id = uuid4()
base_cabin.num = "AS57B2"
base_cabin.type_cabin = "singola"

res_details = create_autospec(Reservation, instance=True)
res_details.id = uuid4()
res_details.cruise = cruise
res_details.cabins = [base_cabin]

@patch('service.reservation_service.db_manager.get_session')
@patch('service.reservation_service.reservation_repo')
def test_get_reservation_details_successful(mock_res_repo, mock_get_session):
    """ Should return a ReservationDetailsSchema obj """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_res_repo.get_reservation_details.return_value = res_details
    mock_res_repo.get_total_price.return_value = 100
    service = ReservationService()
    result = service.get_reservation_details(reservation_id)
    assert isinstance(result, ReservationDetailsSchema)
    mock_get_session.assert_called_once()
    mock_res_repo.get_reservation_details.assert_called_once()
    mock_res_repo.get_total_price.assert_called_once()

@patch('service.reservation_service.db_manager.get_session')
@patch('service.reservation_service.reservation_repo')
def test_get_reservation_details_isnone(mock_res_repo, mock_get_session):
    """ Should raise HTTPException 422 when reservation_data is None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_res_repo.get_reservation_details.return_value = None
    service = ReservationService()
    with pytest.raises(HTTPException) as expt:
        service.get_reservation_details(reservation_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_res_repo.get_reservation_details.assert_called_once()
    mock_res_repo.get_total_price.assert_not_called()

@patch('service.reservation_service.db_manager.get_session')
@patch('service.reservation_service.reservation_repo')
def test_get_reservation_details_price_isnone(mock_res_repo, mock_get_session):
    """ Should raise HTTPException 422 when price is None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_res_repo.get_reservation_details.return_value = res_details
    mock_res_repo.get_total_price.return_value = None
    service = ReservationService()
    with pytest.raises(HTTPException) as expt:
        service.get_reservation_details(reservation_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_res_repo.get_reservation_details.assert_called_once()
    mock_res_repo.get_total_price.assert_called_once()

@patch('service.reservation_service.db_manager.get_session')
@patch('service.reservation_service.reservation_repo')
def test_get_reservation_details_price_isnone(mock_res_repo, mock_get_session):
    """ Should raise HTTPException 422 on model_validation when field type is invalid """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_res_repo.get_reservation_details.return_value = res_details
    mock_res_repo.get_total_price.return_value = "string"
    service = ReservationService()
    with pytest.raises(HTTPException) as expt:
        service.get_reservation_details(reservation_id)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_res_repo.get_reservation_details.assert_called_once()
    mock_res_repo.get_total_price.assert_called_once()
    
filters_input = FilterInput(
    column_search = "customer_email",
    order = "asc"
)

@patch('service.reservation_service.db_manager.get_session')
@patch('service.reservation_service.reservation_repo')
@patch('service.reservation_service.UserRepository')
def test_filter_summary_successful(mock_user_repo, mock_res_repo, mock_get_session):
    """ Should return a list of ReservationSummarySchema objs """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_res_repo.filter_summary.return_value = [summary, summary]
    mock_user_repo_instance = MagicMock()
    mock_user_repo_instance.get_email.return_value = "david@email.com"
    mock_user_repo.return_value = mock_user_repo_instance
    service = ReservationService()
    result = service.filter_summary(filters_input)
    assert isinstance(result, list)
    for elem in result:    
        assert isinstance(elem, ReservationSummarySchema)
        assert elem.num_places == 6
    assert len(result) == 2
    mock_get_session.assert_called_once()
    mock_res_repo.filter_summary.assert_called_once()
    assert mock_user_repo_instance.get_email.call_count == 2

@patch('service.reservation_service.db_manager.get_session')
@patch('service.reservation_service.reservation_repo')
@patch('service.reservation_service.UserRepository')
def test_filter_summary_empty_list(mock_user_repo, mock_res_repo, mock_get_session):
    """ Should return an empty list """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_res_repo.filter_summary.return_value = []
    mock_user_repo_instance = MagicMock()
    mock_user_repo.return_value = mock_user_repo_instance
    service = ReservationService()
    result = service.filter_summary(filters_input)
    assert isinstance(result, list)
    assert len(result) == 0
    mock_get_session.assert_called_once()
    mock_res_repo.filter_summary.assert_called_once()
    mock_user_repo_instance.get_email.assert_not_called()

@patch('service.reservation_service.db_manager.get_session')
@patch('service.reservation_service.reservation_repo')
@patch('service.reservation_service.UserRepository')
def test_filter_summary_isnone(mock_user_repo, mock_res_repo, mock_get_session):
    """ Should raises HTTPexception 422 when filter_summary returns None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_res_repo.filter_summary.return_value = None
    mock_user_repo_instance = MagicMock()
    mock_user_repo.return_value = mock_user_repo_instance
    service = ReservationService()
    with pytest.raises(HTTPException) as expt:
        service.filter_summary(filters_input)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_res_repo.filter_summary.assert_called_once()
    mock_user_repo_instance.get_email.assert_not_called()

@patch('service.reservation_service.db_manager.get_session')
@patch('service.reservation_service.reservation_repo')
@patch('service.reservation_service.UserRepository')
def test_filter_summary_email_isnone(mock_user_repo, mock_res_repo, mock_get_session):
    """ Should raises HTTPexception 422 when get_email returns None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_res_repo.filter_summary.return_value = [summary, summary]
    mock_user_repo_instance = MagicMock()
    mock_user_repo_instance.get_email.return_value = None
    mock_user_repo.return_value = mock_user_repo_instance
    service = ReservationService()
    with pytest.raises(HTTPException) as expt:
        service.filter_summary(filters_input)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_res_repo.filter_summary.assert_called_once()
    mock_user_repo_instance.get_email.assert_called_once()

@patch('service.reservation_service.db_manager.get_session')
@patch('service.reservation_service.reservation_repo')
@patch('service.reservation_service.UserRepository')
def test_filter_summary_model_validation(mock_user_repo, mock_res_repo, mock_get_session):
    """ Should raises HTTPexception 422 on model validation when email type is invalid """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_res_repo.filter_summary.return_value = [summary, summary]
    mock_user_repo_instance = MagicMock()
    mock_user_repo_instance.get_email.return_value = 123
    mock_user_repo.return_value = mock_user_repo_instance
    service = ReservationService()
    with pytest.raises(HTTPException) as expt:
        service.filter_summary(filters_input)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_res_repo.filter_summary.assert_called_once()
    mock_user_repo_instance.get_email.assert_called_once()
