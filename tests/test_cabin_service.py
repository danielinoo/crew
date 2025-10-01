from unittest.mock import MagicMock, create_autospec, patch
import pytest
from uuid import uuid4
from fastapi import HTTPException
from models.cabins import Cabin
from models.ship import Ship
from schema.all_schemas import ListCabinShip
from service.cabin_service import CabinService

mock_session = MagicMock()

@patch('service.cabin_service.db_manager.get_session')
@patch('service.cabin_service.CabinRepository')
def test_check_unique_constr_successful_False(mock_cab_repo, mock_get_session):
    """ Should return False """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cab_repo_instance = MagicMock()
    mock_cab_repo_instance.check_unique_constr.return_value = None
    mock_cab_repo.return_value = mock_cab_repo_instance
    service = CabinService()
    result = service.check_unique_constr(uuid4, "A4G35D")
    assert result == False
    mock_get_session.assert_called_once()
    mock_cab_repo_instance.check_unique_constr.assert_called_once()

@patch('service.cabin_service.db_manager.get_session')
@patch('service.cabin_service.CabinRepository')
def test_check_unique_constr_successful_True(mock_cab_repo, mock_get_session):
    """ Should return True """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cab_repo_instance = MagicMock()
    mock_cab_repo_instance.check_unique_constr.return_value = Cabin()
    mock_cab_repo.return_value = mock_cab_repo_instance
    service = CabinService()
    result = service.check_unique_constr(uuid4, "A4G35D")
    assert result == True
    mock_get_session.assert_called_once()
    mock_cab_repo_instance.check_unique_constr.assert_called_once()

@patch('service.cabin_service.db_manager.get_session')
@patch('service.cabin_service.CabinRepository')
def test_check_unique_constr_invalid_resp(mock_cab_repo, mock_get_session):
    """ Should raise HTTPException 422 when query response is not None | Cabin """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cab_repo_instance = MagicMock()
    mock_cab_repo_instance.check_unique_constr.return_value = "string"
    mock_cab_repo.return_value = mock_cab_repo_instance
    service = CabinService()
    with pytest.raises(HTTPException) as expt:
        service.check_unique_constr(uuid4, "A4G35D")
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cab_repo_instance.check_unique_constr.assert_called_once()

ship = create_autospec(Ship, instance=True)
ship.id = uuid4()
ship.name_ship = "name"

mock_cabin = create_autospec(Cabin, instance=True)
mock_cabin.id = uuid4()
mock_cabin.num = "A465BD"
mock_cabin.ship_id = uuid4()
mock_cabin.num_places = 1
mock_cabin.type_cabin = "singola"
mock_cabin.price = None
mock_cabin.is_enabled = True

@patch('service.cabin_service.db_manager.get_session')
@patch('service.cabin_service.CabinRepository')
def test_get_list_cabin_successful(mock_cab_repo, mock_get_session):
    """ Should return a ListCabinShip obj with a list of cabins """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cab_repo_instance = MagicMock()
    mock_cab_repo_instance.list_cabin.return_value = [mock_cabin, mock_cabin]
    mock_cab_repo.return_value = mock_cab_repo_instance
    service = CabinService()
    result = service.get_list_cabin(ship)
    assert isinstance(result, ListCabinShip)
    assert len(result.cabins) == 2
    mock_get_session.assert_called_once()
    mock_cab_repo_instance.list_cabin.assert_called_once()

@patch('service.cabin_service.db_manager.get_session')
@patch('service.cabin_service.CabinRepository')
def test_get_list_cabin_isnone(mock_cab_repo, mock_get_session):
    """ Should raise TypeError on list_cabin """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cab_repo_instance = MagicMock()
    mock_cab_repo_instance.list_cabin.return_value = None
    mock_cab_repo.return_value = mock_cab_repo_instance
    service = CabinService()
    with pytest.raises(HTTPException) as expt:
        service.get_list_cabin(ship)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_cab_repo_instance.list_cabin.assert_called_once()

@patch('service.cabin_service.db_manager.get_session')
@patch('service.cabin_service.CabinRepository')
def test_get_list_cabin_empty_list(mock_cab_repo, mock_get_session):
    """ Should return a ListCabinShip obj with an empty list for cabins """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cab_repo_instance = MagicMock()
    mock_cab_repo_instance.list_cabin.return_value = []
    mock_cab_repo.return_value = mock_cab_repo_instance
    service = CabinService()
    result = service.get_list_cabin(ship)
    assert isinstance(result, ListCabinShip)
    assert len(result.cabins) == 0
    mock_get_session.assert_called_once()
    mock_cab_repo_instance.list_cabin.assert_called_once()

@patch('service.cabin_service.db_manager.get_session')
@patch('service.cabin_service.CabinRepository')
def test_get_list_cabin_model_validation(mock_cab_repo, mock_get_session):
    """ Should raise HTTPException 422 on model_validation """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_cab_repo_instance = MagicMock()
    mock_cab_repo_instance.list_cabin.return_value = mock_cabin
    mock_cab_repo.return_value = mock_cab_repo_instance
    service = CabinService()
    with pytest.raises(HTTPException) as expt:
        service.get_list_cabin(ship)
    assert expt.value.status_code == 422   
    mock_get_session.assert_called_once()
    mock_cab_repo_instance.list_cabin.assert_called_once()