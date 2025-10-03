from unittest.mock import MagicMock, patch
import pytest
from fastapi import HTTPException

from schema.all_schemas import CountUser
from service.user_service import UserService

mock_session = MagicMock()

mock_stats = MagicMock()
mock_stats.total_users = 100
mock_stats.active_users = 80
mock_stats.inactive_users = 20
mock_stats.total_admins = 10
mock_stats.active_admins = 8
mock_stats.inactive_admins = 2
mock_stats.total_marketing = 15
mock_stats.active_marketing = 12
mock_stats.inactive_marketing = 3
mock_stats.total_customers = 75
mock_stats.active_customers = 60
mock_stats.inactive_customers = 15

@patch('service.user_service.db_manager.get_session')
@patch('service.user_service.rep')
def test_count_user_successful(mock_repo, mock_get_session):
    """ Should return a CountUser obj """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_repo.get_user_stats.return_value = mock_stats
    service = UserService()
    result = service.count_user()
    assert isinstance(result, CountUser)
    mock_get_session.assert_called_once()
    mock_repo.get_user_stats.assert_called_once()

@patch('service.user_service.db_manager.get_session')
@patch('service.user_service.rep')
def test_count_user_model_validation(mock_repo, mock_get_session):
    """ Should raise HTTPException 422 on model_validation """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_stats.active_users = "string"
    mock_repo.get_user_stats.return_value = mock_stats
    service = UserService()
    with pytest.raises(HTTPException) as expt:
        service.count_user()
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mock_repo.get_user_stats.assert_called_once()