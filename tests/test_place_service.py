from unittest.mock import MagicMock, create_autospec, patch
from uuid import uuid4
from fastapi import HTTPException
import pytest
from models.place import Place
from schema.all_schemas import PlaceList
from service.place_service import PlaceService

mock_session = MagicMock()

place = create_autospec(Place, instance=True)
place.id = uuid4()
place.name_place = "name"
place.is_enabled = True
place.img_url = "string"
place.destination_id = uuid4()

@patch('service.place_service.db_manager.get_session')
@patch('service.place_service.PlaceRepository')
def test_list_places_successful(mock_place_repo, mock_get_session):
    """ Should return a list of PlaceBase objs """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_place_repo_instance = MagicMock()
    mock_place_repo_instance.get_by_destination_id.return_value = [place, place, place]
    mock_place_repo.return_value = mock_place_repo_instance
    service = PlaceService()
    result = service.list_places(uuid4())
    assert isinstance(result, list)
    for elem in result:
        assert isinstance(elem, PlaceList)
    assert len(result) == 3
    mock_get_session.assert_called_once()
    mock_place_repo_instance.get_by_destination_id.assert_called_once()

@patch('service.place_service.db_manager.get_session')
@patch('service.place_service.PlaceRepository')
def test_list_places_empty_list(mock_place_repo, mock_get_session):
    """ Should return an empty list """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_place_repo_instance = MagicMock()
    mock_place_repo_instance.get_by_destination_id.return_value = []
    mock_place_repo.return_value = mock_place_repo_instance
    service = PlaceService()
    result = service.list_places(uuid4())
    assert isinstance(result, list)
    assert len(result) == 0
    mock_get_session.assert_called_once()
    mock_place_repo_instance.get_by_destination_id.assert_called_once()

@patch('service.place_service.db_manager.get_session')
@patch('service.place_service.PlaceRepository')
def test_list_places_isnone(mock_place_repo, mock_get_session):
    """ Shold raise HTTPException 422 when places = None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_place_repo_instance = MagicMock()
    mock_place_repo_instance.get_by_destination_id.return_value = None
    mock_place_repo.return_value = mock_place_repo_instance
    service = PlaceService()
    with pytest.raises(HTTPException) as expt:
        service.list_places(uuid4())
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_place_repo_instance.get_by_destination_id.assert_called_once()

@patch('service.place_service.db_manager.get_session')
@patch('service.place_service.PlaceRepository')
def test_list_places_model_validation(mock_place_repo, mock_get_session):
    """ Should raise HTTPException 422 on model_validation when field type is invalid """
    mock_get_session.return_value.__enter__.return_value = mock_session
    place.name_place = 123
    mock_place_repo_instance = MagicMock()
    mock_place_repo_instance.get_by_destination_id.return_value = [place]
    mock_place_repo.return_value = mock_place_repo_instance
    service = PlaceService()
    with pytest.raises(HTTPException) as expt:
        service.list_places(uuid4())
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_place_repo_instance.get_by_destination_id.assert_called_once()
