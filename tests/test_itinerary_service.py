from datetime import datetime
from unittest.mock import MagicMock, create_autospec, patch
import pytest
from uuid import uuid4
from fastapi import HTTPException
from models.cruise import Cruise
from models.destination import Destination
from models.itinerary import Itinerary
from models.reservation import Reservation
from schema.all_schemas import AllItineraryInfo, ItineraryReservations
from service.itinerary_service import ItineraryService

mock_session = MagicMock()

dest = create_autospec(Destination, instance=True)
dest.id = uuid4()
dest.name_destination = "name"
dest.continent = "continent"
dest.type_destination = "Divertente"
dest.is_enabled = True

res = create_autospec(Reservation, instance=True)
res.id = uuid4()

cruise = create_autospec(Cruise, instance=True)
cruise.reservations = [res, res, res]
cruise.id = uuid4()
cruise.name_cruise = "name"
cruise.date_start = datetime(2025, 10, 1, 15, 0)
cruise.date_end = datetime(2025, 10, 1, 15, 0)
cruise.type_cruise = "Per famiglia"
cruise.img_url = "url"
cruise.is_enabled =True

cruise2 = create_autospec(Cruise, instance=True)
cruise2.reservations = [res, res]
cruise2.id = uuid4()
cruise2.name_cruise = "name"
cruise2.date_start = datetime(2025, 10, 1, 15, 0)
cruise2.date_end = datetime(2025, 10, 1, 15, 0)
cruise2.type_cruise = "Per famiglia"
cruise2.img_url = "url"
cruise2.is_enabled =True

it = create_autospec(Itinerary, instance=True)
it.id = uuid4()
it.name_itinerary = "name"
it.cruises = [cruise, cruise2]
it.destinations = [dest, dest]

it2 = create_autospec(Itinerary, instance=True)
it2.id = uuid4()
it2.name_itinerary = "name"
it2.cruises = [cruise, cruise2]
it2.destinations = [dest, dest, dest]

@patch('service.itinerary_service.db_manager.get_session')
@patch('service.itinerary_service.itinerary_repository')
def test_get_itinerary_reservation_successful(mock_it_repo, mock_get_session):
    """ Should return a list of ItineraryReservations objs """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_it_repo.get_itinerary_reservation.return_value = [it, it]
    service = ItineraryService()
    result = service.get_itinerary_reservation()
    assert isinstance(result, list)
    for elem in result: 
        assert isinstance(elem, ItineraryReservations)
        assert elem.count_reservations == 5
    assert len(result) == 2
    mock_get_session.assert_called_once()
    mock_it_repo.get_itinerary_reservation.assert_called_once()
    
@patch('service.itinerary_service.db_manager.get_session')
@patch('service.itinerary_service.itinerary_repository')
def test_get_itinerary_reservation_empty_list(mock_it_repo, mock_get_session):
    """ Should return an empty list """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_it_repo.get_itinerary_reservation.return_value = []
    service = ItineraryService()
    result = service.get_itinerary_reservation()
    assert isinstance(result, list)
    assert len(result) == 0
    mock_get_session.assert_called_once()
    mock_it_repo.get_itinerary_reservation.assert_called_once()
    
@patch('service.itinerary_service.db_manager.get_session')
@patch('service.itinerary_service.itinerary_repository')
def test_get_itinerary_reservation_isnone(mock_it_repo, mock_get_session):
    """ Should raise HTTPException 422 when res_iti is None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_it_repo.get_itinerary_reservation.return_value = None
    service = ItineraryService()
    with pytest.raises(HTTPException) as expt:
        service.get_itinerary_reservation()
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_it_repo.get_itinerary_reservation.assert_called_once()
    
@patch('service.itinerary_service.db_manager.get_session')
@patch('service.itinerary_service.itinerary_repository')
def test_get_itinerary_reservation_model_validation(mock_it_repo, mock_get_session):
    """ Should raise HTTPException 422 on model validation when field type is invalid """
    mock_get_session.return_value.__enter__.return_value = mock_session
    it.name_itinerary = 2
    mock_it_repo.get_itinerary_reservation.return_value = [it]
    service = ItineraryService()
    with pytest.raises(HTTPException) as expt:
        service.get_itinerary_reservation()
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_it_repo.get_itinerary_reservation.assert_called_once()
    
@patch('service.itinerary_service.db_manager.get_session')
@patch('service.itinerary_service.itinerary_repository')
@patch('service.itinerary_service.DestinationRepository')
def test_add_destination_successful(mock_dest_repo, mock_it_repo, mock_get_session):
    """ Should return an AllItineraryInfo obj """
    mock_get_session.return_value.__enter__.return_value = mock_session
    it.name_itinerary = "name"
    mock_it_repo.get_by_id.return_value = it
    mock_dest_repo_instance = MagicMock()
    mock_dest_repo_instance.get_by_id.return_value = dest
    mock_dest_repo.return_value = mock_dest_repo_instance
    mock_it_repo.add_destination.return_value = it2
    service = ItineraryService()
    result = service.add_destination(uuid4(), uuid4())
    assert isinstance(result, AllItineraryInfo)
    assert len(result.destinations) - len(mock_it_repo.get_by_id.return_value.destinations) == 1
    mock_get_session.assert_called_once()
    mock_it_repo.get_by_id.assert_called_once()
    mock_dest_repo_instance.get_by_id.assert_called_once()
    mock_it_repo.add_destination.assert_called_once()

@patch('service.itinerary_service.db_manager.get_session')
@patch('service.itinerary_service.itinerary_repository')
@patch('service.itinerary_service.DestinationRepository')
def test_add_destination_it_isnone(mock_dest_repo, mock_it_repo, mock_get_session):
    """ Should raise HTTPException 422 when itinerary get_by_id is None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_it_repo.get_by_id.return_value = None
    mock_dest_repo_instance = MagicMock()
    mock_dest_repo.return_value = mock_dest_repo_instance
    service = ItineraryService()
    with pytest.raises(HTTPException) as expt:
        service.add_destination(uuid4(), uuid4())
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_it_repo.get_by_id.assert_called_once()
    mock_dest_repo_instance.get_by_id.assert_not_called()
    mock_it_repo.add_destination.assert_not_called()

@patch('service.itinerary_service.db_manager.get_session')
@patch('service.itinerary_service.itinerary_repository')
@patch('service.itinerary_service.DestinationRepository')
def test_add_destination_dest_isnone(mock_dest_repo, mock_it_repo, mock_get_session):
    """ Should raise HTTPException 422 when destination get_by_id is None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_it_repo.get_by_id.return_value = it
    mock_dest_repo_instance = MagicMock()
    mock_dest_repo_instance.get_by_id.return_value = None
    mock_dest_repo.return_value = mock_dest_repo_instance
    service = ItineraryService()
    with pytest.raises(HTTPException) as expt:
        service.add_destination(uuid4(), uuid4())
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_it_repo.get_by_id.assert_called_once()
    mock_dest_repo_instance.get_by_id.assert_called_once()
    mock_it_repo.add_destination.assert_not_called()

@patch('service.itinerary_service.db_manager.get_session')
@patch('service.itinerary_service.itinerary_repository')
@patch('service.itinerary_service.DestinationRepository')
def test_add_destination_add_isnone(mock_dest_repo, mock_it_repo, mock_get_session):
    """ Should raise HTTPException 422 when add_destination returns None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_it_repo.get_by_id.return_value = it
    mock_dest_repo_instance = MagicMock()
    mock_dest_repo_instance.get_by_id.return_value = dest
    mock_dest_repo.return_value = mock_dest_repo_instance
    mock_it_repo.add_destination.return_value = None
    service = ItineraryService()
    with pytest.raises(HTTPException) as expt:
        service.add_destination(uuid4(), uuid4())
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_it_repo.get_by_id.assert_called_once()
    mock_dest_repo_instance.get_by_id.assert_called_once()
    mock_it_repo.add_destination.assert_called_once()

@patch('service.itinerary_service.db_manager.get_session')
@patch('service.itinerary_service.itinerary_repository')
@patch('service.itinerary_service.DestinationRepository')
def test_add_destination_model_validation(mock_dest_repo, mock_it_repo, mock_get_session):
    """ Should raise HTTPException 422 on model validation when field type is invalid """
    mock_get_session.return_value.__enter__.return_value = mock_session
    it2.id = 2
    mock_it_repo.get_by_id.return_value = it
    mock_dest_repo_instance = MagicMock()
    mock_dest_repo_instance.get_by_id.return_value = dest
    mock_dest_repo.return_value = mock_dest_repo_instance
    mock_it_repo.add_destination.return_value = it2
    service = ItineraryService()
    with pytest.raises(HTTPException) as expt:
        service.add_destination(uuid4(), uuid4())
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_it_repo.get_by_id.assert_called_once()
    mock_dest_repo_instance.get_by_id.assert_called_once()
    mock_it_repo.add_destination.assert_called_once()