from datetime import datetime
from unittest.mock import MagicMock, patch
from uuid import uuid4
from fastapi import HTTPException
import pytest
from models.cruise import Cruise
from models.destination import Destination
from schema.all_schemas import AllCruiseInfo, BaseCruiseSchema, CruiseListData, CruiseSummary
from service.cruise_service import CruiseService
from utility.exceptions import NotFoundError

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

mocked_cruise2 = MagicMock()
mocked_cruise2.id = uuid4()
mocked_cruise2.name_cruise = "Sunset Mediterranean"
mocked_cruise2.date_start = datetime(2025, 10, 1, 15, 0)
mocked_cruise2.date_end = datetime(2025, 10, 8, 9, 0)
mocked_cruise2.type_cruise = "Per famiglia"
mocked_cruise2.img_url = "http://example.com/cruise.jpg"
mocked_cruise2.is_enabled = True
mocked_cruise2.itinerary_id = uuid4()
mocked_cruise2.name_itinerary = "Mediterranean Escape"
mocked_cruise2.ship_id = uuid4()
mocked_cruise2.name_ship = "Costa Concordia"
mocked_cruise2.gradoconf = "1"
mocked_cruise2.ship_is_enabled = True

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
def test_get_cruise_list_model_validation(mock_ship_repo, mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 422 on model_validation """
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

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
def test_get_cruise_details_exception(mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 500 when get_cruise_details raises an Exception """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_cruise_details.side_effect = Exception
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.get_cruise_details(cruiseID)
    assert expt.value.status_code == 500
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_cruise_details.assert_called_once()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
def test_get_cruise_details_isnone(mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 422 when get_cruise_details returns None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_cruise_details.return_value = None
    service = CruiseService()
    with pytest.raises(NotFoundError) as expt:
        service.get_cruise_details(cruiseID)
    assert expt.value.status_code == 404
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_cruise_details.assert_called_once()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
def test_get_cruise_details_invalid_response(mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 422 when get_cruise_details returns invalid response """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_cruise_details.return_value = {"id": 4}
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.get_cruise_details(cruiseID)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_cruise_details.assert_called_once()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
def test_get_cruise_details_model_validation(mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 422 on model_validation """
    mocked_cruise = create_mock_cruise_data()
    mocked_cruise.name_cruise = 123
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_cruise_details.return_value = mocked_cruise
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.get_cruise_details(cruiseID)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_cruise_details.assert_called_once()

mocked_cruise_summary = MagicMock()
mocked_cruise_summary.cruise_name = "Mediteranean Adventure"
mocked_cruise_summary.ship_name = "Costia Concordia"
mocked_cruise_summary.itinerary_name = "Mediterranean Escape"
mocked_cruise_summary.continent = "North America"

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
def test_get_cruise_summary_successful(mock_cruise_repo, mock_get_session):
    """ Should return a list of CruiseSummary objs """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.cruise_summary.return_value = [mocked_cruise_summary, mocked_cruise_summary]
    service = CruiseService()
    result = service.get_cruise_summary()
    assert isinstance(result, list)
    assert len(result) == 2
    for cruise in result:
        assert isinstance(cruise, CruiseSummary)
    mock_get_session.assert_called_once()
    mock_cruise_repo.cruise_summary.assert_called_once()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
def test_get_cruise_summary_empty_list(mock_cruise_repo, mock_get_session):
    """ Should return an empty list """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.cruise_summary.return_value = []
    service = CruiseService()
    result = service.get_cruise_summary()
    assert isinstance(result, list)
    assert len(result) == 0
    mock_get_session.assert_called_once()
    mock_cruise_repo.cruise_summary.assert_called_once()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
def test_get_cruise_summary_exception(mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 500 when cruise_summary raises Exception """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.cruise_summary.side_effect = Exception
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.get_cruise_summary()
    assert expt.value.status_code == 500
    mock_get_session.assert_called_once()
    mock_cruise_repo.cruise_summary.assert_called_once()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
def test_get_cruise_summary_isnone(mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 422 when cruise_summary returns None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.cruise_summary.return_value = None
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.get_cruise_summary()
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cruise_repo.cruise_summary.assert_called_once()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
def test_get_cruise_summary_invalid_response(mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 422 when cruise_summary response is invalid """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.cruise_summary.return_value = {"id": 10}
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.get_cruise_summary()
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cruise_repo.cruise_summary.assert_called_once()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
def test_get_cruise_summary_model_validation(mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 422 on model_validation """
    mocked_cruise_summary.cruise_name = 123
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.cruise_summary.return_value = [mocked_cruise_summary]
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.get_cruise_summary()
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cruise_repo.cruise_summary.assert_called_once()

filename = "filename"

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
def test_add_img_successful(mock_cruise_repo, mock_get_session):
    """ Should return a cruise obj """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.add_img.return_value = Cruise()
    service = CruiseService()
    result = service.add_img(cruiseID, filename)
    assert isinstance(result, Cruise)
    mock_get_session.assert_called_once()
    mock_cruise_repo.add_img.assert_called_once()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
def test_add_img_invalid_filename(mock_cruise_repo, mock_get_session):
    """ Should raise TypeError when filename is invalid type """
    filename = 123
    service = CruiseService()
    with pytest.raises(TypeError):
        service.add_img(cruiseID, filename)
    mock_get_session.assert_not_called()
    mock_cruise_repo.add_img.assert_not_called()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
def test_add_img_invalid_response(mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 422 when add_img response is invalid """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.add_img.return_value = {"id": 3}
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.add_img(cruiseID, filename)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cruise_repo.add_img.assert_called_once()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
def test_add_img_returns_none(mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 422 when add_img response is None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.add_img.return_value = None
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.add_img(cruiseID, filename)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cruise_repo.add_img.assert_called_once()

mocked_deparr = MagicMock()
mocked_deparr.cruise_id = uuid4()
mocked_deparr.destination_id = uuid4()
mocked_deparr.arrive = datetime(2025, 10, 8, 9, 0)
mocked_deparr.departure = datetime(2025, 10, 8, 10, 0)

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.DestinationRepository')
def test_add_destination_successful(mock_dest_repo, mock_cruise_repo, mock_get_session):
    """ Should return Cruise obj """
    mock_session = MagicMock()
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_by_id.return_value = Cruise()
    mock_dest_repo_instance = MagicMock()
    mock_dest_repo_instance.get_by_id.return_value = Destination()
    mock_dest_repo.return_value = mock_dest_repo_instance
    association = mocked_deparr
    mock_session.add.return_value = None
    mock_session.commit.return_value = None
    mock_session.refresh.return_value = None
    service = CruiseService()
    result = service.add_destination(mocked_deparr.cruise_id, mocked_deparr.arrive, mocked_deparr.departure, mocked_deparr.destination_id)
    assert isinstance(result, Cruise)
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_by_id.assert_called_once()
    mock_dest_repo_instance.get_by_id.assert_called_once()
    mock_session.add.assert_called_once()
    mock_session.commit.assert_called_once()
    mock_session.refresh.assert_called_once()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.DestinationRepository')
def test_add_destination_cruise_isnone(mock_dest_repo, mock_cruise_repo, mock_get_session):
    """ Should raise NotFoundError on cruise get_by_id """
    mock_session = MagicMock()
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_by_id.return_value = None
    mock_dest_repo_instance = MagicMock()
    service = CruiseService()
    with pytest.raises(NotFoundError) as expt:
        service.add_destination(mocked_deparr.cruise_id, mocked_deparr.arrive, mocked_deparr.departure, mocked_deparr.destination_id)
    assert expt.value.status_code == 404
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_by_id.assert_called_once()
    mock_dest_repo_instance.get_by_id.assert_not_called()
    mock_session.add.assert_not_called()
    mock_session.commit.assert_not_called()
    mock_session.refresh.assert_not_called()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.DestinationRepository')
def test_add_destination_cruise_invalid(mock_dest_repo, mock_cruise_repo, mock_get_session):
    """ Should raise TypeError on cruise get_by_id """
    mock_session = MagicMock()
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_by_id.return_value = {"id": 4}
    mock_dest_repo_instance = MagicMock()
    service = CruiseService()
    with pytest.raises(TypeError):
        service.add_destination(mocked_deparr.cruise_id, mocked_deparr.arrive, mocked_deparr.departure, mocked_deparr.destination_id)
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_by_id.assert_called_once()
    mock_dest_repo_instance.get_by_id.assert_not_called()
    mock_session.add.assert_not_called()
    mock_session.commit.assert_not_called()
    mock_session.refresh.assert_not_called()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.DestinationRepository')
def test_add_destination_cruise_exception(mock_dest_repo, mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 500 on cruise get_by_id """
    mock_session = MagicMock()
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_by_id.side_effect = Exception
    mock_dest_repo_instance = MagicMock()
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.add_destination(mocked_deparr.cruise_id, mocked_deparr.arrive, mocked_deparr.departure, mocked_deparr.destination_id)
    assert expt.value.status_code == 500
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_by_id.assert_called_once()
    mock_dest_repo_instance.get_by_id.assert_not_called()
    mock_session.add.assert_not_called()
    mock_session.commit.assert_not_called()
    mock_session.refresh.assert_not_called()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.DestinationRepository')
def test_add_destination_isnone(mock_dest_repo, mock_cruise_repo, mock_get_session):
    """ Should raise NotFoundError on destination get_by_id """
    mock_session = MagicMock()
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_by_id.return_value = Cruise()
    mock_dest_repo_instance = MagicMock()
    mock_dest_repo_instance.get_by_id.return_value = None
    mock_dest_repo.return_value = mock_dest_repo_instance
    service = CruiseService()
    with pytest.raises(NotFoundError) as expt:
        service.add_destination(mocked_deparr.cruise_id, mocked_deparr.arrive, mocked_deparr.departure, mocked_deparr.destination_id)
    assert expt.value.status_code == 404
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_by_id.assert_called_once()
    mock_dest_repo_instance.get_by_id.assert_called_once()
    mock_session.add.assert_not_called()
    mock_session.commit.assert_not_called()
    mock_session.refresh.assert_not_called()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.DestinationRepository')
def test_add_destination_invalid_response(mock_dest_repo, mock_cruise_repo, mock_get_session):
    """ Should raise TypeError on destination get_by_id """
    mock_session = MagicMock()
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_by_id.return_value = Cruise()
    mock_dest_repo_instance = MagicMock()
    mock_dest_repo_instance.get_by_id.return_value = 1
    mock_dest_repo.return_value = mock_dest_repo_instance
    service = CruiseService()
    with pytest.raises(TypeError):
        service.add_destination(mocked_deparr.cruise_id, mocked_deparr.arrive, mocked_deparr.departure, mocked_deparr.destination_id)
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_by_id.assert_called_once()
    mock_dest_repo_instance.get_by_id.assert_called_once()
    mock_session.add.assert_not_called()
    mock_session.commit.assert_not_called()
    mock_session.refresh.assert_not_called()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.DestinationRepository')
def test_add_destination_exception(mock_dest_repo, mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 500 on destination get_by_id """
    mock_session = MagicMock()
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_by_id.return_value = Cruise()
    mock_dest_repo_instance = MagicMock()
    mock_dest_repo_instance.get_by_id.side_effect = Exception
    mock_dest_repo.return_value = mock_dest_repo_instance
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.add_destination(mocked_deparr.cruise_id, mocked_deparr.arrive, mocked_deparr.departure, mocked_deparr.destination_id)
    assert expt.value.status_code == 500
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_by_id.assert_called_once()
    mock_dest_repo_instance.get_by_id.assert_called_once()
    mock_session.add.assert_not_called()
    mock_session.commit.assert_not_called()
    mock_session.refresh.assert_not_called()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.DestinationRepository')
def test_add_destination_add_exception(mock_dest_repo, mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 500 when add raises Exception """
    mock_session = MagicMock()
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_by_id.return_value = Cruise()
    mock_dest_repo_instance = MagicMock()
    mock_dest_repo_instance.get_by_id.return_value = Destination()
    mock_dest_repo.return_value = mock_dest_repo_instance
    association = mocked_deparr
    mock_session.add.side_effect = Exception
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.add_destination(mocked_deparr.cruise_id, mocked_deparr.arrive, mocked_deparr.departure, mocked_deparr.destination_id)
    assert expt.value.status_code == 500
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_by_id.assert_called_once()
    mock_dest_repo_instance.get_by_id.assert_called_once()
    mock_session.add.assert_called_once()
    mock_session.commit.assert_not_called()
    mock_session.refresh.assert_not_called()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.DestinationRepository')
def test_add_destination_commit_exception(mock_dest_repo, mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 500 when commit raises Exception """
    mock_session = MagicMock()
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_by_id.return_value = Cruise()
    mock_dest_repo_instance = MagicMock()
    mock_dest_repo_instance.get_by_id.return_value = Destination()
    mock_dest_repo.return_value = mock_dest_repo_instance
    association = mocked_deparr
    mock_session.add.return_value = None
    mock_session.commit.side_effect = Exception
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.add_destination(mocked_deparr.cruise_id, mocked_deparr.arrive, mocked_deparr.departure, mocked_deparr.destination_id)
    assert expt.value.status_code == 500
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_by_id.assert_called_once()
    mock_dest_repo_instance.get_by_id.assert_called_once()
    mock_session.add.assert_called_once()
    mock_session.commit.assert_called_once()
    mock_session.refresh.assert_not_called()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.DestinationRepository')
def test_add_destination_refresh_exception(mock_dest_repo, mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 500 when refresh raises Exception """
    mock_session = MagicMock()
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.get_by_id.return_value = Cruise()
    mock_dest_repo_instance = MagicMock()
    mock_dest_repo_instance.get_by_id.return_value = Destination()
    mock_dest_repo.return_value = mock_dest_repo_instance
    association = mocked_deparr
    mock_session.add.return_value = None
    mock_session.commit.return_value = None
    mock_session.refresh.side_effect = Exception
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.add_destination(mocked_deparr.cruise_id, mocked_deparr.arrive, mocked_deparr.departure, mocked_deparr.destination_id)
    assert expt.value.status_code == 500
    mock_get_session.assert_called_once()
    mock_cruise_repo.get_by_id.assert_called_once()
    mock_dest_repo_instance.get_by_id.assert_called_once()
    mock_session.add.assert_called_once()
    mock_session.commit.assert_called_once()
    mock_session.refresh.assert_called_once()

filters_input = MagicMock()
filters_input.column_search = None
filters_input.text = None
filters_input.column_sort = None
filters_input.order = "asc"

mock_base_cruise = MagicMock()
mock_base_cruise.id = uuid4()
mock_base_cruise.name_cruise = "Sunset Mediterranean"
mock_base_cruise.date_start = datetime(2025, 10, 1, 15, 0)
mock_base_cruise.date_end = datetime(2025, 10, 8, 9, 0)
mock_base_cruise.type_cruise = "Per famiglia"
mock_base_cruise.img_url = "http://example.com/cruise.jpg"
mock_base_cruise.is_enabled = True

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
def test_filter_cruises_successful(mock_cruise_repo, mock_get_session):
    """ Should return a list of BaseCruiseSchema objs """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.filter_all.return_value = [mock_base_cruise, mock_base_cruise]
    service = CruiseService()
    result = service.filter_cruises(filters_input)
    assert isinstance(result, list)
    assert len(result) == 2
    for cruise in result:
        assert isinstance(cruise, BaseCruiseSchema)
    mock_get_session.assert_called_once()
    mock_cruise_repo.filter_all.assert_called_once()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
def test_filter_cruises_empty_list(mock_cruise_repo, mock_get_session):
    """ Should return an empty list """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.filter_all.return_value = []
    service = CruiseService()
    result = service.filter_cruises(filters_input)
    assert isinstance(result, list)
    assert len(result) == 0
    mock_get_session.assert_called_once()
    mock_cruise_repo.filter_all.assert_called_once()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
def test_filter_cruises_exception(mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 500 when filter_all raises Exception """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.filter_all.side_effect = Exception
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.filter_cruises(filters_input)
    assert expt.value.status_code == 500
    mock_get_session.assert_called_once()
    mock_cruise_repo.filter_all.assert_called_once()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
def test_filter_invalid_response(mock_cruise_repo, mock_get_session):
    """ Should raise TypeError when filter_all response is invalid """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.filter_all.return_value = 2
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.filter_cruises(filters_input)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cruise_repo.filter_all.assert_called_once()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
def test_filter_model_validation(mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 422 on model_validation """
    mock_base_cruise.name_cruise = 2
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.filter_all.return_value = [mock_base_cruise, mock_base_cruise]
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.filter_cruises(filters_input)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cruise_repo.filter_all.assert_called_once()

def test_partizioni_non_ordinate_successful():
    """ Should return a list in which each elem has len == cabins and sum == guests. Partitions should not repeat nor increase. """
    service = CruiseService()
    result = service.partizioni_nonordinate(5, 3)
    for elem in result:
        assert sum(elem) == 5
        assert len(elem) == 3
        assert elem == sorted(elem, reverse=True)
    unique_partitions = set(tuple(elem) for elem in result)
    assert len(unique_partitions) == len(result)

def test_partizioni_non_ordinate_zero_guests_cabins():
    """ Should return [[]] """
    service = CruiseService()
    result = service.partizioni_nonordinate(0, 0)
    assert len(result) == 1
    assert result == [[]]

def test_tuple_to_map_successful():
    """ Should return a list of dict objs """
    service = CruiseService()
    input_data = [(1, 2, 2, 3), (4, 4), (5, 3)]
    expected = [{1: 1, 2: 2, 3: 1}, {4: 2}, {5: 1, 3: 1}]
    result = service.tuple_to_map(input_data)
    assert result == expected

def test_tuple_to_map_empty_list():
    """ Should return an empty list """
    service = CruiseService()
    result = service.tuple_to_map([])
    assert result == []

def test_tuple_to_map_empty_obj():
    """ Should return a list with only one empty obj """
    service = CruiseService()
    result = service.tuple_to_map([[]])
    assert result == [{}]

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.ShipRepository')
def test_search_filtered_cruises_successful(mock_ship_repo, mock_cruise_repo, mock_get_session):
    """ Should return a list of CruiseListData objs """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mocked_cruise.name_cruise = "Sunset Mediterranean"
    mock_cruise_repo.search_filtered_cruises.return_value = [mocked_cruise2, mocked_cruise]
    mocked_ship_repo_instance = MagicMock()
    mocked_ship_repo_instance.get_cheapest_option.return_value = 100
    mocked_ship_repo_instance.get_most_exp_option.return_value = 600
    mock_ship_repo.return_value = mocked_ship_repo_instance
    service = CruiseService()
    with patch.object(service, 'tuple_to_map', return_value=[{'mocked': 'map'}]) as mock_tuple:
        with patch.object(service, 'partizioni_nonordinate', return_value=[(1, 2), (3, 4)]) as mock_part:
            result = service.search_filtered_cruises(num_guests=2, num_cabins=2)
            assert isinstance(result, list)
            for elem in result:
                assert isinstance(elem, CruiseListData)
            assert len(result) == 2
            assert mock_part.call_count == 2
            mock_part.assert_called_with(2, 2)
            assert mock_tuple.call_count == 2
            assert mocked_ship_repo_instance.get_cheapest_option.call_count == 2
            assert mocked_ship_repo_instance.get_most_exp_option.call_count == 2

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.ShipRepository')
def test_search_filtered_cruises_typeError(mock_ship_repo, mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 422 on search_filtered_cruises """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.search_filtered_cruises.return_value = None
    mocked_ship_repo_instance = MagicMock()
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.search_filtered_cruises(1, 1)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cruise_repo.search_filtered_cruises.assert_called_once()
    mocked_ship_repo_instance.get_cheapest_option.assert_not_called()
    mocked_ship_repo_instance.get_most_exp_option.assert_not_called()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.ShipRepository')
def test_search_filtered_cruises_expt(mock_ship_repo, mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 422 on search_filtered_cruises """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.search_filtered_cruises.side_effect = Exception
    mocked_ship_repo_instance = MagicMock()
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.search_filtered_cruises(1, 1)
    assert expt.value.status_code == 500
    mock_get_session.assert_called_once()
    mock_cruise_repo.search_filtered_cruises.assert_called_once()
    mocked_ship_repo_instance.get_cheapest_option.assert_not_called()
    mocked_ship_repo_instance.get_most_exp_option.assert_not_called()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.ShipRepository')
def test_search_filtered_cruises_empty_list(mock_ship_repo, mock_cruise_repo, mock_get_session):
    """ Should return empty list """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.search_filtered_cruises.return_value = []
    mocked_ship_repo_instance = MagicMock()
    service = CruiseService()
    result = service.search_filtered_cruises(1, 1)
    assert isinstance(result, list)
    assert len(result) == 0
    mock_get_session.assert_called_once()
    mock_cruise_repo.search_filtered_cruises.assert_called_once()
    mocked_ship_repo_instance.get_cheapest_option.assert_not_called()
    mocked_ship_repo_instance.get_most_exp_option.assert_not_called()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.ShipRepository')
def test_search_filtered_cruises_validation_error(mock_ship_repo, mock_cruise_repo, mock_get_session):
    """ Should return 422 Unprocessable Entity on model_validation for invalid field type """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.search_filtered_cruises.return_value = [mocked_cruise, mocked_cruise2]
    mocked_cruise.name_cruise = 123
    mocked_ship_repo_instance = MagicMock()
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        service.search_filtered_cruises(1, 1)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cruise_repo.search_filtered_cruises.assert_called_once()
    mocked_ship_repo_instance.get_cheapest_option.assert_not_called()
    mocked_ship_repo_instance.get_most_exp_option.assert_not_called()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.ShipRepository')
def test_search_filtered_cruises_cheapest_expt(mock_ship_repo, mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 500 on get_cheapest_option """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.search_filtered_cruises.return_value = [mocked_cruise2, mocked_cruise]
    mocked_ship_repo_instance = MagicMock()
    mocked_ship_repo_instance.get_cheapest_option.side_effect = Exception
    mock_ship_repo.return_value = mocked_ship_repo_instance
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        with patch.object(service, 'tuple_to_map', return_value=[{'mocked': 'map'}]) as mock_tuple:
            with patch.object(service, 'partizioni_nonordinate', return_value=[(1, 2), (3, 4)]) as mock_part:
                service.search_filtered_cruises(num_guests=2, num_cabins=2)
    assert expt.value.status_code == 500
    mock_get_session.assert_called_once()
    mock_cruise_repo.search_filtered_cruises.assert_called_once()
    assert mock_part.call_count == 2
    assert mock_tuple.call_count == 2
    mocked_ship_repo_instance.get_cheapest_option.assert_called_once()
    mocked_ship_repo_instance.get_most_exp_option.assert_not_called()

@patch('service.cruise_service.db_manager.get_session')
@patch('service.cruise_service.cruise_repository')
@patch('service.cruise_service.ShipRepository')
def test_search_filtered_cruises_mostExp_expt(mock_ship_repo, mock_cruise_repo, mock_get_session):
    """ Should raise HTTPException 500 on get_most_exp_option """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cruise_repo.search_filtered_cruises.return_value = [mocked_cruise2, mocked_cruise]
    mocked_ship_repo_instance = MagicMock()
    mocked_ship_repo_instance.get_cheapest_option.return_value = 100
    mocked_ship_repo_instance.get_most_exp_option.side_effect = Exception
    mock_ship_repo.return_value = mocked_ship_repo_instance
    service = CruiseService()
    with pytest.raises(HTTPException) as expt:
        with patch.object(service, 'tuple_to_map', return_value=[{'mocked': 'map'}]) as mock_tuple:
            with patch.object(service, 'partizioni_nonordinate', return_value=[(1, 2), (3, 4)]) as mock_part:
                service.search_filtered_cruises(num_guests=2, num_cabins=2)
    assert expt.value.status_code == 500
    mock_get_session.assert_called_once()
    mock_cruise_repo.search_filtered_cruises.assert_called_once()
    assert mock_part.call_count == 2
    assert mock_tuple.call_count == 2
    mocked_ship_repo_instance.get_cheapest_option.assert_called_once()
    mocked_ship_repo_instance.get_most_exp_option.assert_called_once()
