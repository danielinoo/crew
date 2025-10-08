from unittest.mock import MagicMock, create_autospec, patch
from uuid import uuid4
from fastapi import HTTPException
import pytest
from models.cabins import Cabin
from models.ship import Ship
from schema.all_schemas import CabinDB, CabinsListData
from service.ship_service import ShipService

mock_session = MagicMock()

cabin = create_autospec(Cabin, instance=True)
cabin.id = uuid4()
cabin.num = "A6B3V7"
cabin.ship_id = uuid4()
cabin.type_cabin = "famigliare"
cabin.num_places = 4
cabin.price = 39

ship = create_autospec(Ship, instance=True)

@patch('service.ship_service.db_manager.get_session')
@patch('service.ship_service.ship_repository')
def test_get_cabins_successful(mock_ship_repo, mock_get_session):
    """ Should return a CabinsListData obj with a list of cabins """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_ship_repo.get_by_id.return_value = ship
    mock_ship_repo.get_available_cabins.return_value = [cabin, cabin]
    mock_ship_repo.get_lowest_available_price.return_value = 39
    mock_ship_repo.get_highest_available_price.return_value = 39
    service = ShipService()
    result = service.get_cabins(uuid4(), uuid4())
    assert isinstance(result, CabinsListData)
    assert len(result.cabins) == 2
    mock_get_session.assert_called_once()
    mock_ship_repo.get_by_id.assert_called_once()
    mock_ship_repo.get_available_cabins.assert_called_once()
    mock_ship_repo.get_lowest_available_price.assert_called_once()
    mock_ship_repo.get_highest_available_price.assert_called_once()

@patch('service.ship_service.db_manager.get_session')
@patch('service.ship_service.ship_repository')
def test_get_cabins_empty_list(mock_ship_repo, mock_get_session):
    """ Should return a CabinsListData obj with an empty list """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_ship_repo.get_by_id.return_value = ship
    mock_ship_repo.get_available_cabins.return_value = []
    mock_ship_repo.get_lowest_available_price.return_value = None
    mock_ship_repo.get_highest_available_price.return_value = None
    service = ShipService()
    result = service.get_cabins(uuid4(), uuid4())
    assert isinstance(result, CabinsListData)
    assert len(result.cabins) == 0
    mock_get_session.assert_called_once()
    mock_ship_repo.get_by_id.assert_called_once()
    mock_ship_repo.get_available_cabins.assert_called_once()
    mock_ship_repo.get_lowest_available_price.assert_called_once()
    mock_ship_repo.get_highest_available_price.assert_called_once()

@patch('service.ship_service.db_manager.get_session')
@patch('service.ship_service.ship_repository')
def test_get_cabins_ship_isnone(mock_ship_repo, mock_get_session):
    """ Should raise HTTPException 422 when get_by_id is None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_ship_repo.get_by_id.return_value = None
    service = ShipService()
    with pytest.raises(HTTPException) as expt:
        service.get_cabins(uuid4(), uuid4())
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_ship_repo.get_by_id.assert_called_once()
    mock_ship_repo.get_available_cabins.assert_not_called()
    mock_ship_repo.get_lowest_available_price.assert_not_called()
    mock_ship_repo.get_highest_available_price.assert_not_called()

@patch('service.ship_service.db_manager.get_session')
@patch('service.ship_service.ship_repository')
def test_get_cabins_model_validation(mock_ship_repo, mock_get_session):
    """ Should raise HTTPException 422 on model_validation when field type is invalid """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_ship_repo.get_by_id.return_value = ship
    mock_ship_repo.get_available_cabins.return_value = cabin
    service = ShipService()
    with pytest.raises(HTTPException) as expt:
        service.get_cabins(uuid4(), uuid4())
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_ship_repo.get_by_id.assert_called_once()
    mock_ship_repo.get_available_cabins.assert_called_once()
    mock_ship_repo.get_lowest_available_price.assert_called_once()
    mock_ship_repo.get_highest_available_price.assert_called_once()

@patch('service.ship_service.db_manager.get_session')
@patch('service.ship_service.ship_repository')
def get_filtered_cabins_successful_with_prices(mock_ship_repo, mock_get_session):
    """ Should return a list of CabinDB objs when min_price and max_price are passed as params """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_ship_repo.get_by_id.return_value = ship
    mock_ship_repo.get_filtered_cabins.return_value = [cabin, cabin]
    service = ShipService()
    result = service.get_filtered_cabins(uuid4(), uuid4(), 0, 0, 2, 30, 100)
    assert isinstance(result, list)
    for cabin in result:
        assert isinstance(cabin, CabinDB)
        assert cabin.type_cabin == "famigliare"
        assert cabin.price >= 30 and cabin.price <= 100
    mock_get_session.assert_called_once()
    mock_ship_repo.get_by_id.assert_called_once()
    mock_ship_repo.get_filtered_cabins.assert_called_once()

@patch('service.ship_service.db_manager.get_session')
@patch('service.ship_service.ship_repository')
def get_filtered_cabins_successful_without_prices(mock_ship_repo, mock_get_session):
    """ Should return a list of CabinDB objs when min_price and max_price are not passed as params """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_ship_repo.get_by_id.return_value = ship
    mock_ship_repo.get_filtered_cabins.return_value = [cabin, cabin]
    service = ShipService()
    result = service.get_filtered_cabins(uuid4(), uuid4(), 0, 0, 2)
    assert isinstance(result, list)
    assert len(result) == 2
    for cabin in result:
        assert isinstance(cabin, CabinDB)
        assert cabin.type_cabin == "famigliare"
    mock_get_session.assert_called_once()
    mock_ship_repo.get_by_id.assert_called_once()
    mock_ship_repo.get_filtered_cabins.assert_called_once()

@patch('service.ship_service.db_manager.get_session')
@patch('service.ship_service.ship_repository')
def get_filtered_cabins_empty_list(mock_ship_repo, mock_get_session):
    """ Should return an empty list """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_ship_repo.get_by_id.return_value = ship
    mock_ship_repo.get_filtered_cabins.return_value = []
    service = ShipService()
    result = service.get_filtered_cabins(uuid4(), uuid4(), 0, 0, 2)
    assert isinstance(result, list)
    assert len(result) == 0
    mock_get_session.assert_called_once()
    mock_ship_repo.get_by_id.assert_called_once()
    mock_ship_repo.get_filtered_cabins.assert_called_once()

@patch('service.ship_service.db_manager.get_session')
@patch('service.ship_service.ship_repository')
def get_filtered_cabins_ship_isnone(mock_ship_repo, mock_get_session):
    """ Should raise HTTPException 422 when ship is None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_ship_repo.get_by_id.return_value = None
    service = ShipService()
    with pytest.raises(HTTPException) as expt:
        service.get_filtered_cabins(uuid4(), uuid4(), 0, 0, 2)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_ship_repo.get_by_id.assert_called_once()
    mock_ship_repo.get_filtered_cabins.assert_not_called()

@patch('service.ship_service.db_manager.get_session')
@patch('service.ship_service.ship_repository')
def get_filtered_cabins_isnone_cabins(mock_ship_repo, mock_get_session):
    """ Should raise HTTPException 422 when available_cabins is None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_ship_repo.get_by_id.return_value = ship
    mock_ship_repo.get_filtered_cabins.return_value = None
    service = ShipService()
    with pytest.raises(HTTPException) as expt:
        service.get_filtered_cabins(uuid4(), uuid4(), 0, 0, 2)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_ship_repo.get_by_id.assert_called_once()
    mock_ship_repo.get_filtered_cabins.assert_called_once()

@patch('service.ship_service.db_manager.get_session')
@patch('service.ship_service.ship_repository')
def get_filtered_cabins_model_validation(mock_ship_repo, mock_get_session):
    """ Should raise HTTPException 422 on model_validation when field type is invalid """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_ship_repo.get_by_id.return_value = ship
    cabin.num = 2453
    mock_ship_repo.get_filtered_cabins.return_value = [cabin, cabin]
    service = ShipService()
    with pytest.raises(HTTPException) as expt:
        service.get_filtered_cabins(uuid4(), uuid4(), 0, 0, 2)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_ship_repo.get_by_id.assert_called_once()
    mock_ship_repo.get_filtered_cabins.assert_called_once()
