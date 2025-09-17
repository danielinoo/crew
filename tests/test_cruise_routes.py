import pytest
from unittest.mock import Mock, patch
from uuid import uuid4
from routes.cruise_routes import (
    get_cruise_list,
    cruise_summary,
    get_cruise
)

class TestCruiseRoutes:

    @pytest.fixture
    def mock_cruise_service(self):
        return Mock()
    
    @pytest.fixture
    def mock_ship_service(self):
        return Mock()

    @pytest.fixture
    def sample_cruise_id(self):
        return uuid4()
    
    @pytest.fixture
    def sample_cruise_data(self):
        return {
            "id": uuid4(),
            "name": "Test Cruise",
            "ship_id": uuid4()
        }
    
    @patch('routes.cruise_routes.cruise_service')
    def test_get_cruise_list_success(self, mock_service):
        # Arrange
        expected_cruises = [{"id": "1", "name": "Cruise 1"}]
        mock_service.get_cruise_list.return_value = expected_cruises
        # Act
        result = get_cruise_list()
        # Assert
        assert result == expected_cruises
        mock_service.get_cruise_list.assert_called_once()

    @patch('routes.cruise_routes.cruise_service')
    def test_cruise_summary_success(self, mock_service):
        # Arrange
        expected_summary = {"total_cruises": 10, "active_cruises": 8}
        mock_service.get_cruise_summary.return_value = expected_summary
        # Act
        result = cruise_summary()
        # Assert
        assert result == expected_summary
        mock_service.get_cruise_summary.assert_called_once()
    
    @patch('routes.cruise_routes.cruise_service')
    def test_get_cruise_success(self, mock_service, sample_cruise_id):
        # Arrange
        expected_cruise = {"id": sample_cruise_id, "name": "Test Cruise"}
        mock_service.get_cruise_details.return_value = expected_cruise
        # Act
        result = get_cruise(sample_cruise_id)
        # Assert
        assert result == expected_cruise
        mock_service.get_cruise_details.assert_called_once_with(sample_cruise_id)