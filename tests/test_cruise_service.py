from datetime import datetime
from unittest.mock import MagicMock, patch
from uuid import uuid4
from fastapi import HTTPException
import pytest
from models.cruise import Cruise
from schema.all_schemas import AllCruiseInfo, CruiseListData
from service.cruise_service import CruiseService

cruiseID = uuid4()

mocked_cruise = MagicMock()
mocked_cruise.id = uuid4()
mocked_cruise.name_cruise = "Sunset Mediterranean"
mocked_cruise.date_start = datetime(2025, 10, 1, 15, 0)
mocked_cruise.date_end = datetime(2025, 10, 8, 9, 0)
mocked_cruise.type_cruise = "Per famiglia"
mocked_cruise.img_url = "http://example.com/cruise.jpg"
mocked_cruise.is_enabled = True
mocked_cruise.itinerary_id = uuid4()
mocked_cruise.name_itinerary = "Mediterranean Escape"
mocked_cruise.ship_id = uuid4()
mocked_cruise.name_ship = "Costa Concordia"
mocked_cruise.gradoconf = "1"
mocked_cruise.ship_is_enabled = True

mock_session = MagicMock()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.ShipRepository')
def test_get_cruise_list_successful(mock_ship_repo, mock_cruise_repo, mock_get_session):
    """ Should return a list of CruiseListData obj """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_all_cruises_data.return_value = [mocked_cruise, mocked_cruise]
    mocked_ship_repo_instance = MagicMock()
    mocked_ship_repo_instance.get_lowest_available_price.return_value = 35
    mock_ship_repo.return_value = mocked_ship_repo_instance
    service = CruiseService()
    result = service.get_cruise_list()
    assert isinstance(result, list)
    assert len(result) == 2
    for cruise in result:
        assert isinstance(cruise, CruiseListData)
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_all_cruises_data.assert_called_once()
    assert mocked_ship_repo_instance.get_lowest_available_price.call_count == 2

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.ShipRepository')
def test_get_cruise_list_empty_list(mock_ship_repo, mock_cruise_repo, mock_get_session):
    """ Should return an empty list """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_all_cruises_data.return_value = []
    mocked_ship_repo_instance = MagicMock()
    service = CruiseService()
    result = service.get_cruise_list()
    assert isinstance(result, list)
    assert len(result) == 0
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_all_cruises_data.assert_called_once()
    mocked_ship_repo_instance.get_lowest_available_price.assert_not_called()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.ShipRepository')
def test_get_cruise_list_cruise_repo_expt(mock_ship_repo, mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 500 when get_all_cruises_data raises an Exception """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_all_cruises_data.side_effect = Exception
    mocked_ship_repo_instance = MagicMock()
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.get_cruise_list()
    assert expt.value.status_code == 500
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_all_cruises_data.assert_called_once()
    mocked_ship_repo_instance.get_lowest_available_price.assert_not_called()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.ShipRepository')
def test_get_cruise_list_isnone(mock_ship_repo, mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 422 when get_all_cruises_data is None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_all_cruises_data.return_value = None
    mocked_ship_repo_instance = MagicMock()
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.get_cruise_list()
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_all_cruises_data.assert_called_once()
    mocked_ship_repo_instance.get_lowest_available_price.assert_not_called()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.ShipRepository')
def test_get_cruise_list_invalid_response(mock_ship_repo, mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 422 when get_all_cruises_data is invalid type """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_all_cruises_data.return_value = {"id": 2}
    mocked_ship_repo_instance = MagicMock()
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.get_cruise_list()
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_all_cruises_data.assert_called_once()
    mocked_ship_repo_instance.get_lowest_available_price.assert_not_called()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.ShipRepository')
def test_get_cruise_list_ship_repo_expt(mock_ship_repo, mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 500 when get_lowest_available_price raises Exception """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_all_cruises_data.return_value = [mocked_cruise, mocked_cruise]
    mocked_ship_repo_instance = MagicMock()
    mocked_ship_repo_instance.get_lowest_available_price.side_effect = Exception
    mock_ship_repo.return_value = mocked_ship_repo_instance
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.get_cruise_list()
    assert expt.value.status_code == 500
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_all_cruises_data.assert_called_once()
    mocked_ship_repo_instance.get_lowest_available_price.assert_called_once()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.ShipRepository')
def test_get_cruise_list_lowestprice_isnone(mock_ship_repo, mock_cruise_repo, mock_get_session):
    """ Should return a list of CruiseListData obj when get_lowest_available_price returns None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_all_cruises_data.return_value = [mocked_cruise, mocked_cruise]
    mocked_ship_repo_instance = MagicMock()
    mocked_ship_repo_instance.get_lowest_available_price.side_effect = None
    mock_ship_repo.return_value = mocked_ship_repo_instance
    service = CruiseService()
    result = service.get_cruise_list()
    assert isinstance(result, list)
    assert len(result) == 2
    for cruise in result:
        assert isinstance(cruise, CruiseListData)
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_all_cruises_data.assert_called_once()
    assert mocked_ship_repo_instance.get_lowest_available_price.call_count == 2

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.ShipRepository')
def test_get_cruise_list_invalid_price(mock_ship_repo, mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 422 when get_lowest_available_price response is invalid """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_all_cruises_data.return_value = [mocked_cruise, mocked_cruise]
    mocked_ship_repo_instance = MagicMock()
    mocked_ship_repo_instance.get_lowest_available_price.side_effect = "string"
    mock_ship_repo.return_value = mocked_ship_repo_instance
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.get_cruise_list()
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_all_cruises_data.assert_called_once()
    mocked_ship_repo_instance.get_lowest_available_price.assert_called_once()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.ShipRepository')
def test_get_cruise_list_invalid_cruise(mock_ship_repo, mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 422 when cruise obj is invalid """
    mocked_cruise = MagicMock()
    mocked_cruise.id = uuid4()
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_all_cruises_data.return_value = [mocked_cruise, mocked_cruise]
    mocked_ship_repo_instance = MagicMock()
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.get_cruise_list()
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_all_cruises_data.assert_called_once()
    mocked_ship_repo_instance.get_lowest_available_price.assert_not_called()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.ShipRepository')
def test_get_cruise_list_cruise_validation(mock_ship_repo, mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 422 when mocked_cruise has an invalid field type """
    mocked_cruise.name_cruise = 123
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_all_cruises_data.return_value = [mocked_cruise, mocked_cruise]
    mocked_ship_repo_instance = MagicMock()
    mock_ship_repo.return_value = mocked_ship_repo_instance
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.get_cruise_list()
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_all_cruises_data.assert_called_once()
    mocked_ship_repo_instance.get_lowest_available_price.assert_called_once()

def create_mock_cruise_data():
    mock_destination = MagicMock()
    mock_destination.id = uuid4()
    mock_destination.name_destination = "Bahamas"
    mock_destination.continent = "North America"
    mock_destination.type_destination = "Divertente"
    mock_destination.is_enabled = True

    mock_deparr = MagicMock()
    mock_deparr.id = uuid4()
    mock_deparr.arrive = datetime(2025, 10, 10, 14, 0)
    mock_deparr.departure = datetime(2025, 10, 10, 9, 0)
    mock_deparr.destination = mock_destination

    mock_ship = MagicMock()
    mock_ship.id = uuid4()
    mock_ship.name_ship = "Costa Concordia"
    mock_ship.is_enabled = True
    mock_ship.gradoconf = "1"

    mock_itinerary = MagicMock()
    mock_itinerary.id = uuid4()
    mock_itinerary.name_itinerary = "Mediterranean Adventure"

    mock_cruise_data = MagicMock()
    mock_cruise_data.id = uuid4()
    mock_cruise_data.name_cruise = "Mediteranean Adventure"
    mock_cruise_data.date_start = datetime(2025, 9, 9, 10, 0)
    mock_cruise_data.date_end = datetime(2025, 9, 9, 10, 5)
    mock_cruise_data.type_cruise = "Per famiglia"
    mock_cruise_data.img_url = "string"
    mock_cruise_data.is_enabled = True
    mock_cruise_data.ship = mock_ship
    mock_cruise_data.itinerary = mock_itinerary
    mock_cruise_data.destination_associations = [mock_deparr]

    return mock_cruise_data

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
def test_get_cruise_details_successful(mock_cruise_repo, mock_get_session):
    """ Should return an AllCruiseInfo obj """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_cruise_details.return_value = create_mock_cruise_data()
    service = CruiseService()
    result = service.get_cruise_details(cruiseID)
    assert isinstance(result, AllCruiseInfo)
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_cruise_details.assert_called_once()

# @patch('service.cruise_service.db_manager.get_session')
# @patch('service.cruise_service.cruise_repository')
# def test_get_cruise_details_invalid_id(mock_cruise_repo, mock_get_session):
#     """ Should raise HTTPException 422 """
#     cruiseID = "1"
#     service = CruiseService()
#     with pytest.raises(HTTPException) as expt:
#         service.get_cruise_details(cruiseID)
#     assert expt.value.status_code == 422
#     mock_get_session.assert_not_called()
#     mock_cruise_repo.get_cruise_details.assert_not_called()