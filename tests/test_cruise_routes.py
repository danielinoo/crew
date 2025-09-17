from datetime import datetime
from unittest.mock import patch
from uuid import uuid4
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError, ResponseValidationError
from fastapi.testclient import TestClient
import pytest

from routes.list_routes import main_routers
from schema.all_schemas import AllCruiseInfo, BaseDestinationSchema, BaseShipSchema, CruiseCreationSchema, CruiseListData, CruiseSummary, DepArrSchema, UserSchema
from utility.exceptions import NotFoundError

app = FastAPI()
app.include_router(main_routers)
client = TestClient(app)

base_url = "/api/v0/cruise"

mocked_cruiselistdata = [CruiseListData(
    id= str(uuid4()),
    name_cruise= "Sunset Mediterranean",
    date_start= datetime(2025, 10, 1, 15, 0),
    date_end= datetime(2025, 10, 8, 9, 0),
    type_cruise= "Per famiglia",
    img_url= "http://example.com/cruise.jpg",
    is_enabled= True,
    itinerary_id= str(uuid4()),
    name_itinerary= "Mediterranean Escape",
    ship= BaseShipSchema(
        id= str(uuid4()),
        name_ship= "Ocean Explorer",
        gradoconf= "5",
        is_enabled= True
        ),
    lowest_price= 899.99,
    highest_price= 1599.99
)]

mocked_allcruiseinfo = AllCruiseInfo(
    id= str(uuid4()),
    name_cruise= "Sunset Mediterranean",
    date_start= datetime(2025, 10, 1, 15, 0),
    date_end= datetime(2025, 10, 8, 9, 0),
    type_cruise= "Per famiglia",
    img_url= "http://example.com/cruise.jpg",
    is_enabled= True,
    ship= BaseShipSchema(
        id= str(uuid4()),
        name_ship= "Ocean Explorer",
        gradoconf= "5",
        is_enabled= True
    ),
    itinerary_id= str(uuid4()),
    itinerary_name= "Mediterranean Escape",
    destination_associations=[DepArrSchema(
        id=str(uuid4()),
        arrive=datetime(2025, 10, 1, 15, 0),
        departure=datetime(2025, 10, 1, 15, 0),
        destination=BaseDestinationSchema(
            id=str(uuid4()),
            name_destination="Ostia",
            continent="Europe",
            type_destination="Divertente",
            is_enabled=True
        )
    )]
)

cruise_id = uuid4()

@patch('routes.cruise_routes.cruise_service')
def test_get_cruise_list_successful(mock_service):
    """ Should return a 200 OK response with a valid list of cruises """
    mock_service.get_cruise_list.return_value = mocked_cruiselistdata
    response = client.get(base_url)
    assert response.status_code == 200

@patch('routes.cruise_routes.cruise_service')
def test_get_cruise_empty_list(mock_service):
    """ Should return a 200 OK response with an empty list """
    mock_service.get_cruise_list.return_value = []
    response = client.get(base_url)
    assert response.status_code == 200

@patch('routes.cruise_routes.cruise_service')
def test_get_cruise_list_validation_error(mock_service):
    """ Should raise a ResponseValidationError """
    expected_cruises = [{"id": "1", "name": "Cruise 1"}]
    mock_service.get_cruise_list.return_value = expected_cruises
    with pytest.raises(ResponseValidationError):
        client.get(base_url)
    mock_service.get_cruise_list.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_get_cruise_list_none_response(mock_service):
    """ Should raise a ResponseValidationError """
    mock_service.get_cruise_list.return_value = None
    with pytest.raises(ResponseValidationError):
        client.get(base_url)
    mock_service.get_cruise_list.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_cruise_summary_successful(mock_service):
    """ Should return 200 OK with list of cruise summaries """
    mock_summary = [CruiseSummary(
        cruise_name = "Sunset Mediterranean",
        ship_name = "Ocean Explorer",
        itinerary_name = "Mediterranean Escape",
        continent = "Europe"
    )]
    mock_service.get_cruise_summary.return_value = mock_summary
    response = client.get(f"{base_url}/summary")
    assert response.status_code == 200

@patch('routes.cruise_routes.cruise_service')
def test_cruise_summary_empty(mock_service):
    """ Should return 200 OK with an empty list """
    mock_service.get_cruise_summary.return_value = []
    response = client.get(f"{base_url}/summary")
    assert response.status_code == 200

@patch('routes.cruise_routes.cruise_service')
def test_cruise_summary_validation_error(mock_service):
    """ Should raise ResponseValidationError """
    mock_summary = [{"id": "1", "name": "Cruise 1"}]
    mock_service.get_cruise_summary.return_value = mock_summary
    with pytest.raises(ResponseValidationError):
        client.get(f"{base_url}/summary")
    mock_service.get_cruise_summary.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_cruise_summary_none_response(mock_service):
    """ Should raise ResponseValidationError """
    mock_service.get_cruise_summary.return_value = None
    with pytest.raises(ResponseValidationError):
        client.get(f"{base_url}/summary")
    mock_service.get_cruise_summary.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_get_cruise_successful(mock_service):
    """ Should return a 200 OK response and a cruise obj """
    mock_service.get_cruise_details.return_value = mocked_allcruiseinfo
    response = client.get(f"{base_url}/{cruise_id}")
    assert response.status_code == 200

@patch('routes.cruise_routes.cruise_service')
def test_get_cruise_invalid_cruiseid(mock_service):
    """ Should return status_code 422 Unprocessable Entity """
    cruise_id = "1"
    mock_service.get_cruise_details.return_value = mocked_allcruiseinfo
    response = client.get(f"{base_url}/{cruise_id}")
    mock_service.get_cruise_details.assert_not_called()
    assert response.status_code == 422

@patch('routes.cruise_routes.cruise_service')
def test_get_cruise_isnone(mock_service):
    """ Should raise NotFoundError when cruise obj is None """
    mock_service.get_cruise_details.return_value = None
    response = client.get(f"{base_url}/{cruise_id}")
    assert response.status_code == 404
    mock_service.get_cruise_details.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_get_cruise_validation_error(mock_service):
    """ Should raise ResponseValidationError """
    mock_service.get_cruise_details.return_value = [{"id": "1", "name": "Cruise 1"}]
    with pytest.raises(ResponseValidationError):
        client.get(f"{base_url}/{cruise_id}")
    mock_service.get_cruise_details.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_create_cruise_successful(mock_service):
    """ Should return 200 OK and a CruiseCreationSchema obj """
    authorized_user = UserSchema(
        id=str(uuid4()),
        email="ciao@ciao.it",
        password="ciaociao",
        type_user="admin"
    )
    mocked_schema = CruiseCreationSchema(
        ship_id=str(uuid4()),
        itinerary_id=str(uuid4()),
        name_cruise="Sunset Mediterranean",
        date_start=datetime(2025, 10, 1, 15, 0),
        date_end=datetime(2025, 10, 1, 15, 0),
        type_cruise="Per famiglia e bambini"
    )
    mock_service.add.return_value = mocked_schema
    response = client.post(base_url, headers={"session": authorized_user, "authorization": authorized_user}, json=mocked_schema.model_dump_json())
    assert response.status_code == 200
