
from datetime import datetime
from unittest.mock import patch
from uuid import uuid4
from schema.all_schemas import CruiseCreationSchema

base_url = "/api/v0/cruise"

@patch('routes.cruise_routes.cruise_service')
def test_create_cruise_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK and a CruiseCreationSchema obj """
    mocked_schema = CruiseCreationSchema(
        ship_id=uuid4(),
        itinerary_id=uuid4(),
        name_cruise="Sunset Mediterranean",
        date_start=datetime(2025, 10, 1, 15, 0),
        date_end=datetime(2025, 10, 1, 15, 0),
        type_cruise='Per famiglia e bambini'
    )
    mock_service.add.return_value = mocked_schema
    response = client_mocked_session_user.post(base_url, json=mocked_schema.model_dump(mode="json"))
    assert response.status_code == 200

@patch('routes.cruise_routes.cruise_service')
def test_create_cruise_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    mocked_schema = CruiseCreationSchema(
        ship_id=uuid4(),
        itinerary_id=uuid4(),
        name_cruise="Sunset Mediterranean",
        date_start=datetime(2025, 10, 1, 15, 0),
        date_end=datetime(2025, 10, 1, 15, 0),
        type_cruise="Per famiglia e bambini"
    )
    mock_service.add.return_value = mocked_schema
    response = client_mocked_session_user_unauthorized.post(base_url, json=mocked_schema.model_dump(mode="json"))
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"


@patch('routes.cruise_routes.cruise_service')
def test_create_cruise_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    mocked_schema = CruiseCreationSchema(
        ship_id=uuid4(),
        itinerary_id=uuid4(),
        name_cruise="Sunset Mediterranean",
        date_start=datetime(2025, 10, 1, 15, 0),
        date_end=datetime(2025, 10, 1, 15, 0),
        type_cruise="Per famiglia e bambini"
    )
    mock_service.add.return_value = mocked_schema
    response = client_mocked_session_user_error.post(base_url, json=mocked_schema.model_dump(mode="json"))
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"

