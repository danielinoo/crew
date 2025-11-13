from datetime import datetime
from unittest.mock import patch
from uuid import uuid4
from fastapi import FastAPI
from fastapi.exceptions import ResponseValidationError
from fastapi.testclient import TestClient
import pytest
from models.cruise import Cruise
from routes.list_routes import main_routers
from schema.all_schemas import AllCruiseInfo, BaseCruiseSchema, BaseDestinationSchema, BaseShipSchema, CabinDB, CabinsListData, CruiseListData, CruiseResponse, CruiseSummary, DepArrOutput, DepArrSchema, StatData

app = FastAPI()
app.include_router(main_routers)
client = TestClient(app)

base_url = "/api/v0/cruise"

mocked_cruiseListData = [CruiseListData(
    id= uuid4(),
    name_cruise= "Sunset Mediterranean",
    date_start= datetime(2025, 10, 1, 15, 0),
    date_end= datetime(2025, 10, 8, 9, 0),
    type_cruise= "Per famiglia",
    img_url= "http://example.com/cruise.jpg",
    is_enabled= True,
    itinerary_id= uuid4(),
    name_itinerary= "Mediterranean Escape",
    ship= BaseShipSchema(
        id= uuid4(),
        name_ship= "Ocean Explorer",
        gradoconf= "5",
        is_enabled= True
    ),
    lowest_price= 899.99,
    highest_price= 1599.99
)]

mocked_allCruiseInfo = AllCruiseInfo(
    id= uuid4(),
    created_at= datetime.now(),
    updated_at= datetime.now(),
    name_cruise= "Sunset Mediterranean",
    date_start= datetime(2025, 10, 1, 15, 0),
    date_end= datetime(2025, 10, 8, 9, 0),
    type_cruise= "Per famiglia",
    img_url= "http://example.com/cruise.jpg",
    is_enabled= True,
    ship= BaseShipSchema(
        id= uuid4(),
        name_ship= "Ocean Explorer",
        gradoconf= "5",
        is_enabled= True
    ),
    itinerary_id= uuid4(),
    itinerary_name= "Mediterranean Escape",
    destination_associations=[DepArrSchema(
        id=uuid4(),
        arrive=datetime(2025, 10, 1, 15, 0),
        departure=datetime(2025, 10, 1, 15, 0),
        destination=BaseDestinationSchema(
            id=uuid4(),
            name_destination="Ostia",
            continent="Europe",
            type_destination="Divertente",
            is_enabled=True
        )
    )]
)

mock_depArrOutput = DepArrOutput(
    id=uuid4(),
    destination_id=uuid4(),
    arrive=datetime(2025, 10, 1, 15, 0),
    departure=datetime(2025, 10, 1, 15, 0),
    name_destination="Name"
)

mocked_CruiseFiltersInput = {
    "num_guests": 1,
    "num_cabins": 1,
    "name_itinerary": "Mediterranean Escape",
    "date_start": datetime.now().isoformat(),
    "date_end": datetime.now().isoformat(),
    "cruise_type": ["Per famiglia e bambini"],
    "gradoconf": ["5"]
}

mocked_cruiseCreationSchema = {
    "ship_id": str(uuid4()),
    "itinerary_id": str(uuid4()),
    "name_cruise": "Sunset Mediterranean",
    "date_start": datetime(2026, 10, 1, 15, 0).isoformat(),
    "date_end": datetime(2026, 10, 1, 15, 0).isoformat(),
    "type_cruise": "Per famiglia e bambini"
}

mocked_cruiseUpdateSchema = {
    "ship_id": str(uuid4()),
    "itinerary_id": str(uuid4()),
    "name_cruise": "Sunset Mediterranean",
    "date_start": datetime(2025, 10, 1, 15, 0).isoformat(),
    "date_end": datetime(2025, 10, 1, 15, 0).isoformat(),
    "type_cruise": "Luna di miele tradizionale"
}

mocked_cruiseResponse = CruiseResponse(
    id=uuid4(),
    created_at=datetime.now(), 
    updated_at=datetime.now(),
    name_cruise="Sunset Mediterranean",
    date_start=datetime(2025, 10, 1, 15, 0),
    date_end=datetime(2025, 10, 1, 15, 0),
    type_cruise="Luna di miele tradizionale",
    ship_id=uuid4(),
    itinerary_id=uuid4(),
    is_enabled=True
)
   
mocked_CabinsFiltersInput = {
    "num_guests": 2,
    "singola": 0,
    "doppia": 2,
    "famigliare": 0,
    "min_price": 0,
    "max_price": 100
}

mocked_depArr = {
    "arrive": datetime(2025, 10, 1, 15, 0).isoformat(),
    "departure": datetime(2025, 10, 1, 15, 0).isoformat(),
    "destination_id": str(uuid4())
}

mocked_baseCruiseSchema = BaseCruiseSchema(
    id=uuid4(),
    name_cruise= "Sunset Mediterranean",
    date_start= datetime(2025, 10, 1, 15, 0),
    date_end= datetime(2025, 10, 8, 9, 0),
    type_cruise= "Per famiglia",
    img_url= "http://example.com/cruise.jpg",
    is_enabled= True
)

mocked_cabinDB = CabinDB(
    id=uuid4(),
    num="ab45",
    ship_id=uuid4(),
    type_cabin="singola",
    num_places=1,
    price=50
)

mocked_cabinsListData = CabinsListData(
    lowest_price=50,
    highest_price=50,
    cabins=[mocked_cabinDB]
)

mocked_filters_input = {"order": "asc"}

mock_statData = StatData(
    count_reservations=140,
    count_cruise=22,
    count_destination=200
)

mock_depArrDelete = [str(uuid4()), str(uuid4()), str(uuid4()), str(uuid4())]

cruise_id = uuid4()

@patch('routes.cruise_routes.cruise_service')
def test_get_cruise_list_successful(mock_service):
    """ Should return a 200 OK response with a valid list of cruises """
    mock_service.get_cruise_list.return_value = mocked_cruiseListData
    response = client.get(base_url)
    assert response.status_code == 200
    mock_service.get_cruise_list.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_get_cruise_empty_list(mock_service):
    """ Should return a 200 OK response with an empty list """
    mock_service.get_cruise_list.return_value = []
    response = client.get(base_url)
    assert response.status_code == 200
    mock_service.get_cruise_list.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_get_cruise_list_invalid_response(mock_service):
    """ Should raise a ResponseValidationError """
    invalid_cruises = [{"id": "1", "name": "Cruise 1"}]
    mock_service.get_cruise_list.return_value = invalid_cruises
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
def test_cruise_summary_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.get(f"{base_url}/summary")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_cruise_summary.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_cruise_summary_unauhtorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.get(f"{base_url}/summary")
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.get_cruise_summary.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_cruise_summary_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK with list of cruise summaries """
    mock_summary = [CruiseSummary(
        cruise_name = "Sunset Mediterranean",
        ship_name = "Ocean Explorer",
        itinerary_name = "Mediterranean Escape",
        continent = "Europe"
    )]
    mock_service.get_cruise_summary.return_value = mock_summary
    response = client_mocked_session_user.get(f"{base_url}/summary")
    assert response.status_code == 200
    mock_service.get_cruise_summary.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_cruise_summary_empty(mock_service, client_mocked_session_user):
    """ Should return 200 OK with an empty list """
    mock_service.get_cruise_summary.return_value = []
    response = client_mocked_session_user.get(f"{base_url}/summary")
    assert response.status_code == 200
    mock_service.get_cruise_summary.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_cruise_summary_validation_error(mock_service,client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_summary = [{"id": "1", "name": "Cruise 1"}]
    mock_service.get_cruise_summary.return_value = mock_summary
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.get(f"{base_url}/summary")
    mock_service.get_cruise_summary.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_cruise_summary_none_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.get_cruise_summary.return_value = None
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.get(f"{base_url}/summary")
    mock_service.get_cruise_summary.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_get_cruise_successful(mock_service):
    """ Should return a 200 OK response and a cruise obj """
    mock_service.get_cruise_details.return_value = mocked_allCruiseInfo
    response = client.get(f"{base_url}/{cruise_id}")
    assert response.status_code == 200
    mock_service.get_cruise_details.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_get_cruise_invalid_cruiseid(mock_service):
    """ Should return 422 Unprocessable Entity """
    cruise_id = "1"
    response = client.get(f"{base_url}/{cruise_id}")
    assert response.status_code == 422
    mock_service.get_cruise_details.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_get_cruise_isnone(mock_service):
    """ Should return 404 NotFoundError when cruise obj is None """
    mock_service.get_cruise_details.return_value = None
    response = client.get(f"{base_url}/{cruise_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Cruise not found"
    mock_service.get_cruise_details.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_get_cruise_invalid_response(mock_service):
    """ Should raise ResponseValidationError """
    mock_service.get_cruise_details.return_value = [{"id": "1", "name": "Cruise 1"}]
    with pytest.raises(ResponseValidationError):
        client.get(f"{base_url}/{cruise_id}")
    mock_service.get_cruise_details.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_create_cruise_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.post(base_url, json=mocked_cruiseCreationSchema)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.create_cruise.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_create_cruise_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.post(base_url, json=mocked_cruiseCreationSchema)
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.create_cruise.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_create_cruise_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK and a CruiseCreationSchema obj """
    mock_service.create_cruise.return_value = mocked_cruiseCreationSchema
    response = client_mocked_session_user.post(base_url, json=mocked_cruiseCreationSchema)
    assert response.status_code == 200
    mock_service.create_cruise.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_create_cruise_invalid_body(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_schema = {
        "ship_id": "string",
        "itinerary_id": str(uuid4()),
        "name_cruise": "nome",
        "date_start": datetime.now().isoformat(),
        "date_end": datetime.now().isoformat(),
        "type_cruise": "Per Famiglia"
    }
    response = client_mocked_session_user.post(base_url, json=mocked_schema)
    assert response.status_code == 422
    mock_service.create_cruise.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_create_cruise_empty_str(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_schema = {
        "ship_id": str(uuid4()),
        "itinerary_id": str(uuid4()),
        "name_cruise": " ",
        "date_start": datetime.now().isoformat(),
        "date_end": datetime.now().isoformat(),
        "type_cruise": "Per Famiglia"
    }
    response = client_mocked_session_user.post(base_url, json=mocked_schema)
    assert response.status_code == 422
    mock_service.create_cruise.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_create_cruise_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.create_cruise.return_value = [{"id": "1", "name": "Cruise 1"}]
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.post(base_url, json=mocked_cruiseCreationSchema)
    mock_service.create_cruise.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_update_cruise_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.put(f"{base_url}/{cruise_id}", json=mocked_cruiseUpdateSchema)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_by_id.assert_not_called()
    mock_service.cruise_update.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_update_cruise_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.put(f"{base_url}/{cruise_id}", json=mocked_cruiseUpdateSchema)
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.get_by_id.assert_not_called()
    mock_service.cruise_update.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_update_cruise_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK and CruiseResponse obj """
    mock_service.get_by_id.return_value = Cruise()
    mock_service.cruise_update.return_value = mocked_cruiseResponse
    response = client_mocked_session_user.put(f"{base_url}/{cruise_id}", json=mocked_cruiseUpdateSchema)
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()
    mock_service.cruise_update.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_update_cruise_invalid_id(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity when cruise_id is invalid type """
    cruise_id = "1"
    response = client_mocked_session_user.put(f"{base_url}/{cruise_id}", json=mocked_cruiseUpdateSchema)
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.cruise_update.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_update_cruise_invalid_body(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity when request body is invalid """
    mocked_cruiseUpdateSchema = {"name_cruise": 123}
    response = client_mocked_session_user.put(f"{base_url}/{cruise_id}", json=mocked_cruiseUpdateSchema)
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.cruise_update.assert_not_called()
    
@patch('routes.cruise_routes.cruise_service')
def test_update_cruise_empty_str(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity when request body is invalid """
    mocked_cruiseUpdateSchema = {"name_cruise": ""}
    response = client_mocked_session_user.put(f"{base_url}/{cruise_id}", json=mocked_cruiseUpdateSchema)
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.cruise_update.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_update_cruise_invalid_cruise_response(mock_service, client_mocked_session_user):
    """ Should raise TypeError on cruise = get_by_id() """
    mock_service.get_by_id.return_value = [{"id": "1", "name": "Cruise 1"}]
    with pytest.raises(TypeError):
        client_mocked_session_user.put(f"{base_url}/{cruise_id}", json=mocked_cruiseUpdateSchema)
    mock_service.get_by_id.assert_called_once()
    mock_service.cruise_update.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_update_cruise_isnone(mock_service, client_mocked_session_user):
    """ Should return 404 NotFoundError with message Cruise not found """
    mock_service.get_by_id.return_value = None
    response = client_mocked_session_user.put(f"{base_url}/{cruise_id}", json=mocked_cruiseUpdateSchema)
    assert response.status_code == 404
    assert response.json()["detail"] == "Cruise not found"
    mock_service.get_by_id.assert_called_once()
    mock_service.cruise_update.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_update_cruise_invalid_update_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.get_by_id.return_value = Cruise()
    mock_service.cruise_update.return_value = [{"id": "1", "name": "Cruise 1"}]
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.put(f"{base_url}/{cruise_id}", json=mocked_cruiseUpdateSchema)
    mock_service.get_by_id.assert_called_once()
    mock_service.cruise_update.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_delete_cruise_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.delete(f"{base_url}/{cruise_id}")
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.get_by_id.assert_not_called()
    mock_service.deactivate.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_delete_cruise_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.delete(f"{base_url}/{cruise_id}")
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.get_by_id.assert_not_called()
    mock_service.deactivate.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_delete_cruise_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK and CruiseResponse obj """
    mock_service.get_by_id.return_value = Cruise()
    mock_service.deactivate.return_value = mocked_cruiseResponse
    response = client_mocked_session_user.delete(f"{base_url}/{cruise_id}")
    assert response.status_code == 200
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_delete_cruise_invalid_id(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    cruise_id = "1"
    response = client_mocked_session_user.delete(f"{base_url}/{cruise_id}")
    assert response.status_code == 422
    mock_service.get_by_id.assert_not_called()
    mock_service.deactivate.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_delete_cruise_invalid_cruise_response(mock_service, client_mocked_session_user):
    """ Should raise TypeError on get_by_id """
    mock_service.get_by_id.return_value = [{"id": "1", "name": "Cruise 1"}]
    with pytest.raises(TypeError):
        client_mocked_session_user.delete(f"{base_url}/{cruise_id}")
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_delete_cruise_isnone(mock_service, client_mocked_session_user):
    """ Should return NotFoundError with message Cruise not found """
    mock_service.get_by_id.return_value = None
    response = client_mocked_session_user.delete(f"{base_url}/{cruise_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Cruise not found"
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_delete_cruise_invalid_delete_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError on delete """
    mock_service.get_by_id.return_value = Cruise()
    mock_service.deactivate.return_value = [{"id": "1", "name": "Cruise 1"}]
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.delete(f"{base_url}/{cruise_id}")
    mock_service.get_by_id.assert_called_once()
    mock_service.deactivate.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_add_destinations_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.put(f"{base_url}/add_destinations/{cruise_id}", json=[mocked_depArr])
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.add_destinations.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_add_destinations_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.put(f"{base_url}/add_destinations/{cruise_id}", json=[mocked_depArr])
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.add_destinations.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_add_destinations_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK and a BaseCruiseSchema obj """
    mock_service.add_destinations.return_value = mocked_baseCruiseSchema
    response = client_mocked_session_user.put(f"{base_url}/add_destinations/{cruise_id}", json=[mocked_depArr])
    assert response.status_code == 200
    mock_service.add_destinations.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_add_destinations_invalid_id(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity when invalid id """
    cruise_id = "1"
    response = client_mocked_session_user.put(f"{base_url}/add_destinations/{cruise_id}", json=[mocked_depArr])
    assert response.status_code == 422
    mock_service.add_destinations.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_add_destinations_invalid_body(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity when invalid body """
    mocked_depArr = {"arrive": "today",
                    "departure": datetime.now().isoformat(),
                    "destination_id": str(uuid4())
                }
    response = client_mocked_session_user.put(f"{base_url}/add_destinations/{cruise_id}", json=mocked_depArr)
    assert response.status_code == 422
    mock_service.add_destinations.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_add_destinations_invalid_add_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError on add_destination """
    mock_service.add_destinations.return_value = [{"id": "1", "name": "Cruise 1"}]
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.put(f"{base_url}/add_destinations/{cruise_id}", json=[mocked_depArr])
    mock_service.add_destinations.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_search_filtered_cruises_successful(mock_service):
    """ Should return 200 OK and a list of cruiselistdata """
    mock_service.search_filtered_cruises.return_value = mocked_cruiseListData
    response = client.post(f"{base_url}/filtered_cruises", json=mocked_CruiseFiltersInput)
    assert response.status_code == 200
    mock_service.search_filtered_cruises.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_search_filtered_cruises_empty_list(mock_service):
    """ Should return 200 OK and an empty list """
    mock_service.search_filtered_cruises.return_value = []
    response = client.post(f"{base_url}/filtered_cruises", json=mocked_CruiseFiltersInput)
    assert response.status_code == 200
    mock_service.search_filtered_cruises.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_search_filtered_cruises_invalid_input(mock_service):
    """ Should raise ValidationError """
    mocked_input = {
        "num_guests": 1, 
        "num_cabins": 1, 
        "name_itinerary": "Mediterranean Escape", 
        "date_start": datetime.now().isoformat(), 
        "date_end": 123, 
        "cruise_type": ["Per famiglia e bambini"], 
        "gradoconf": ["5"]
    }
    response = client.post(f"{base_url}/filtered_cruises", json=mocked_input)
    assert response.status_code == 422
    mock_service.search_filtered_cruises.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_search_filtered_cruises_invalid_response(mock_service):
    """ Should raise ResponseValidationError """
    mock_service.search_filtered_cruises.return_value = [{"id": "1", "name": "Cruise 1"}]
    with pytest.raises(ResponseValidationError):
        client.post(f"{base_url}/filtered_cruises", json=mocked_CruiseFiltersInput)
    mock_service.search_filtered_cruises.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_search_filtered_cruises_too_many_cabins(mock_service):
    """ Should raise ValueError when num_cabins > num_guests """
    mocked_input = {
        "num_guests" : 1,
        "num_cabins" : 2,
        "name_itinerary" : "Mediterranean Escape",
        "date_start" : datetime.now().isoformat(),
        "date_end" : datetime.now().isoformat(),
        "cruise_type" : ["Per famiglia e bambini"],
        "gradoconf" : ["5"]
    }
    response = client.post(f"{base_url}/filtered_cruises", json=mocked_input)
    assert response.status_code == 422
    mock_service.search_filtered_cruises.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_search_filtered_cruises_no_cabins(mock_service):
    """ Should raise ValueError when num_cabins = 0 but num_guests > 0"""
    mocked_input = {
        "num_guests" : 12,
        "num_cabins" : 0,
        "name_itinerary" : "Mediterranean Escape",
        "date_start" : datetime.now().isoformat(),
        "date_end" : datetime.now().isoformat(),
        "cruise_type" : ["Per famiglia e bambini"],
        "gradoconf" : ["5"]
    }
    response = client.post(f"{base_url}/filtered_cruises", json=mocked_input)
    assert response.status_code == 422
    mock_service.search_filtered_cruises.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_search_filtered_cruises_inconsistent_dates(mock_service):
    """ Should raise ValueError when date_start > date_end """
    mocked_input = {
        "num_guests" : 1,
        "num_cabins" : 1,
        "name_itinerary" : "Mediterranean Escape",
        "date_start" : datetime(2026, 10, 1, 15, 0).isoformat(),
        "date_end" : datetime(2025, 10, 1, 15, 0).isoformat(),
        "cruise_type" : ["Per famiglia e bambini"],
        "gradoconf" : ["5"]
    }
    response = client.post(f"{base_url}/filtered_cruises", json=mocked_input)
    assert response.status_code == 422
    mock_service.search_filtered_cruises.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_search_cruises_no_user(mock_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.post(f"{base_url}/filter", json=mocked_filters_input)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    mock_service.filter_cruises.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_search_cruises_unauthorized(mock_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """ 
    response = client_mocked_session_user_unauthorized.post(f"{base_url}/filter", json=mocked_filters_input)
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    mock_service.filter_cruises.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_search_cruises_successful(mock_service, client_mocked_session_user):
    """ Should return 200 OK and a list of cruiselistdata """
    mock_service.filter_cruises.return_value = mocked_cruiseListData
    response = client_mocked_session_user.post(f"{base_url}/filter", json=mocked_filters_input)
    assert response.status_code == 200
    mock_service.filter_cruises.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_search_cruises_empty_list(mock_service, client_mocked_session_user):
    """ Should return 200 OK and an empty list """
    mock_service.filter_cruises.return_value = []
    response = client_mocked_session_user.post(f"{base_url}/filter", json=mocked_filters_input)
    assert response.status_code == 200
    mock_service.filter_cruises.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_search_cruises_invalid_body(mock_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    mocked_input = {"order": "string"}
    response = client_mocked_session_user.post(f"{base_url}/filter", json=mocked_input)
    assert response.status_code == 422
    mock_service.filter_cruises.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_search_cruises_invalid_response(mock_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    mock_service.filter_cruises.return_value = [{"id": "1", "name": "Cruise 1"}]
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.post(f"{base_url}/filter", json=mocked_filters_input)
    mock_service.filter_cruises.assert_called_once()

@patch('routes.cruise_routes.ship_service')
@patch('routes.cruise_routes.cruise_service')
def test_get_cabins_by_cruiseId_successful(mock_cruise_service, mock_ship_service):
    """ Should return 200 OK with CabinsListData obj """
    mock_cruise_service.get_by_id.return_value = Cruise()
    mock_ship_service.get_cabins.return_value = mocked_cabinsListData
    response = client.get(f"{base_url}/get_available_cabins/{cruise_id}")
    assert response.status_code == 200
    mock_cruise_service.get_by_id.assert_called_once()
    mock_ship_service.get_cabins.assert_called_once()

@patch('routes.cruise_routes.ship_service')
@patch('routes.cruise_routes.cruise_service')
def test_get_cabins_by_cruiseId_invalid_id(mock_cruise_service, mock_ship_service):
    """ Should return 422 Unprocessable Entity """
    cruise_id = "1"
    response = client.get(f"{base_url}/get_available_cabins/{cruise_id}")
    assert response.status_code == 422
    mock_cruise_service.get_by_id.assert_not_called()
    mock_ship_service.get_cabins.assert_not_called()

@patch('routes.cruise_routes.ship_service')
@patch('routes.cruise_routes.cruise_service')
def test_get_cabins_by_cruiseId_cruise_isnone(mock_cruise_service, mock_ship_service):
    """ Should return 404 NotFoundError """
    mock_cruise_service.get_by_id.return_value = None
    response = client.get(f"{base_url}/get_available_cabins/{cruise_id}")
    assert response.status_code == 404
    mock_cruise_service.get_by_id.assert_called_once()
    mock_ship_service.get_cabins.assert_not_called()

@patch('routes.cruise_routes.ship_service')
@patch('routes.cruise_routes.cruise_service')
def test_get_cabins_by_cruiseId_invalid_getbyid_response(mock_cruise_service, mock_ship_service):
    """ Should raise TypeError on get_by_id """
    mock_cruise_service.get_by_id.return_value = [{"id": "1", "name": "Cruise 1"}]
    with pytest.raises(TypeError):
        client.get(f"{base_url}/get_available_cabins/{cruise_id}")
    mock_cruise_service.get_by_id.assert_called_once()
    mock_ship_service.get_cabins.assert_not_called()

@patch('routes.cruise_routes.ship_service')
@patch('routes.cruise_routes.cruise_service')
def test_get_cabins_by_cruiseId_invalid_getcabins_response(mock_cruise_service, mock_ship_service):
    """ Should raise ResponseValidationError on get_cabins """
    mock_cruise_service.get_by_id.return_value = Cruise()
    mock_ship_service.get_cabins.return_value = [{"id": "1", "name": "Cruise 1"}]
    with pytest.raises(ResponseValidationError):
        client.get(f"{base_url}/get_available_cabins/{cruise_id}")
    mock_cruise_service.get_by_id.assert_called_once()
    mock_ship_service.get_cabins.assert_called_once()

@patch('routes.cruise_routes.ship_service')
@patch('routes.cruise_routes.cruise_service')
def test_get_filtered_cabins_successful(mock_cruise_service, mock_ship_service):
    """ Should return 200 OK and a list of CabinDB obj """
    mock_cruise_service.get_by_id.return_value = Cruise()
    mock_ship_service.get_filtered_cabins.return_value = [mocked_cabinDB]
    response = client.post(f"{base_url}/filtered_cabins/{cruise_id}", json=mocked_CabinsFiltersInput)
    assert response.status_code == 200
    mock_cruise_service.get_by_id.assert_called_once()
    mock_ship_service.get_filtered_cabins.assert_called_once()
    
@patch('routes.cruise_routes.ship_service')
@patch('routes.cruise_routes.cruise_service')
def test_get_filtered_cabins_empty_list(mock_cruise_service, mock_ship_service):
    """ Should return 200 OK and an empty list """
    mock_cruise_service.get_by_id.return_value = Cruise()
    mock_ship_service.get_filtered_cabins.return_value = []
    response = client.post(f"{base_url}/filtered_cabins/{cruise_id}", json=mocked_CabinsFiltersInput)
    assert response.status_code == 200
    mock_cruise_service.get_by_id.assert_called_once()
    mock_ship_service.get_filtered_cabins.assert_called_once()

@patch('routes.cruise_routes.ship_service')
@patch('routes.cruise_routes.cruise_service')
def test_get_filtered_cabins_invalid_id(mock_cruise_service, mock_ship_service):
    """ Should return 422 Unprocessable Entity """
    cruise_id = "1"
    mocked_input = {
        "num_guests": 2,
        "singola": 0,
        "doppia": 1,
        "famigliare": 0
    }
    response = client.post(f"{base_url}/filtered_cabins/{cruise_id}", json=mocked_input)
    assert response.status_code == 422
    mock_cruise_service.get_by_id.assert_not_called()
    mock_ship_service.get_filtered_cabins.assert_not_called()

@patch('routes.cruise_routes.ship_service')
@patch('routes.cruise_routes.cruise_service')
def test_get_filtered_cabins_invalid_body(mock_cruise_service, mock_ship_service):
    """ Should return 422 Unprocessable Entity """
    mocked_input = {"num_guests": "tre",
                    "singola": 1,
                    "doppia": 1,
                    "famigliare": 0}
    response = client.post(f"{base_url}/filtered_cabins/{cruise_id}", json=mocked_input)
    assert response.status_code == 422
    mock_cruise_service.get_by_id.assert_not_called()
    mock_ship_service.get_filtered_cabins.assert_not_called()

@patch('routes.cruise_routes.ship_service')
@patch('routes.cruise_routes.cruise_service')
def test_get_filtered_cabins_inconsistent_prices(mock_cruise_service, mock_ship_service):
    """ Should return 422 Unprocessable Entity """
    mocked_input = {
        "num_guests": 3,
        "singola": 1,
        "doppia": 1,
        "famigliare": 0,
        "min_price": 60,
        "max_price": 30
        }
    response = client.post(f"{base_url}/filtered_cabins/{cruise_id}", json=mocked_input)
    assert response.status_code == 422
    mock_cruise_service.get_by_id.assert_not_called()
    mock_ship_service.get_filtered_cabins.assert_not_called()

@patch('routes.cruise_routes.ship_service')
@patch('routes.cruise_routes.cruise_service')
def test_get_filtered_cabins_too_many_cabins(mock_cruise_service, mock_ship_service):
    """ Should return 422 Unprocessable Entity """
    mocked_input = {
        "num_guests": 3,
        "singola": 1,
        "doppia": 1,
        "famigliare": 2
    }
    response = client.post(f"{base_url}/filtered_cabins/{cruise_id}", json=mocked_input)
    assert response.status_code == 422
    mock_cruise_service.get_by_id.assert_not_called()
    mock_ship_service.get_filtered_cabins.assert_not_called()

@patch('routes.cruise_routes.ship_service')
@patch('routes.cruise_routes.cruise_service')
def test_get_filtered_cabins_invalid_cruise_response(mock_cruise_service, mock_ship_service):
    """ Should raise TypeError on get_by_id """
    mock_cruise_service.get_by_id.return_value = [{"id": "1", "name": "Cruise 1"}]
    with pytest.raises(TypeError):
       client.post(f"{base_url}/filtered_cabins/{cruise_id}", json=mocked_CabinsFiltersInput)
    mock_cruise_service.get_by_id.assert_called_once()
    mock_ship_service.get_filtered_cabins.assert_not_called()

@patch('routes.cruise_routes.ship_service')
@patch('routes.cruise_routes.cruise_service')
def test_get_filtered_cabins_invalid_cabins_response(mock_cruise_service, mock_ship_service):
    """ Should raise ResponseValidationError on get_filtered_cabins """
    mock_cruise_service.get_by_id.return_value = Cruise()
    mock_ship_service.get_filtered_cabins.return_value = [{"id": "1", "name": "Cruise 1"}]
    with pytest.raises(ResponseValidationError):
       client.post(f"{base_url}/filtered_cabins/{cruise_id}", json=mocked_CabinsFiltersInput)
    mock_cruise_service.get_by_id.assert_called_once()
    mock_ship_service.get_filtered_cabins.assert_called_once()

@patch('routes.cruise_routes.ship_service')
@patch('routes.cruise_routes.cruise_service')
def test_get_filtered_cabins_cruise_isnone(mock_cruise_service, mock_ship_service):
    """ Should return 404 NotFoundError """
    mock_cruise_service.get_by_id.return_value = None
    response = client.post(f"{base_url}/filtered_cabins/{cruise_id}", json=mocked_CabinsFiltersInput)
    assert response.status_code == 404
    mock_cruise_service.get_by_id.assert_called_once()
    mock_ship_service.get_filtered_cabins.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_get_stat_successful(cruise_service):
    """ Should return 200 OK """
    cruise_service.get_stat.return_value = mock_statData
    response = client.get(f"{base_url}/stat")
    assert response.status_code == 200
    cruise_service.get_stat.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_get_stat_invalid_response(cruise_service):
    """ Should raise ResponseValidationError """
    cruise_service.get_stat.return_value = mocked_allCruiseInfo
    with pytest.raises(ResponseValidationError):
        client.get(f"{base_url}/stat")
    cruise_service.get_stat.assert_called_once()
    
@patch('routes.cruise_routes.cruise_service')
def test_get_stat_none_response(cruise_service):
    """ Should raise ResponseValidationError """
    cruise_service.get_stat.return_value = None
    with pytest.raises(ResponseValidationError):
        client.get(f"{base_url}/stat")
    cruise_service.get_stat.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_get_depArr_successful(cruise_service):
    """ Should return 200 OK with list of DepArrOutput """
    cruise_service.get_by_id.return_value = Cruise()
    cruise_service.get_depArr.return_value = [mock_depArrOutput]
    response = client.get(f"{base_url}/depArr/{cruise_id}")
    assert response.status_code == 200
    cruise_service.get_by_id.assert_called_once()
    cruise_service.get_depArr.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_get_depArr_invalid_id(cruise_service):
    """ Should return 422 Unprocessable Entity """
    cruise_id = "string"
    response = client.get(f"{base_url}/depArr/{cruise_id}")
    assert response.status_code == 422
    cruise_service.get_by_id.assert_not_called()
    cruise_service.get_depArr.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_get_depArr_cruise_notfound(cruise_service):
    """ Should return 404 NotFoundError when cruise is None """
    cruise_service.get_by_id.return_value = None
    response = client.get(f"{base_url}/depArr/{cruise_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Cruise not found"
    cruise_service.get_by_id.assert_called_once()
    cruise_service.get_depArr.assert_not_called()
    
@patch('routes.cruise_routes.cruise_service')
def test_get_depArr_typeerror(cruise_service):
    """ Should raise TypeError on cruise = get_by_id() """
    cruise_service.get_by_id.return_value = {"name": 1234}
    with pytest.raises(TypeError):
        client.get(f"{base_url}/depArr/{cruise_id}")
    cruise_service.get_by_id.assert_called_once()
    cruise_service.get_depArr.assert_not_called()
    
@patch('routes.cruise_routes.cruise_service')
def test_get_depArr_invalid_response(cruise_service):
    """ Should raise ResponseValidationError """
    cruise_service.get_by_id.return_value = Cruise()
    cruise_service.get_depArr.return_value = [mock_statData]
    with pytest.raises(ResponseValidationError):
        client.get(f"{base_url}/depArr/{cruise_id}")
    cruise_service.get_by_id.assert_called_once()
    cruise_service.get_depArr.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_remove_destinations_no_user(cruise_service, client_mocked_session_user_error):
    """ Should return 401 AuthError and message Token non presente """
    response = client_mocked_session_user_error.request(method="DELETE", url=f"{base_url}/remove_destinations/{cruise_id}", json=mock_depArrDelete)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token non presente"
    cruise_service.delete_destinations.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_remove_destinations_unauhtorized(cruise_service, client_mocked_session_user_unauthorized):
    """ Should return 403 Forbidden and message Utente non autorizzato """
    response = client_mocked_session_user_unauthorized.request(method="DELETE", url=f"{base_url}/remove_destinations/{cruise_id}", json=mock_depArrDelete)
    assert response.status_code == 403
    assert response.json()["detail"] == "Utente non autorizzato"
    cruise_service.delete_destinations.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_remove_destinations_successful(cruise_service, client_mocked_session_user):
    """ Should return 200 OK """
    cruise_service.delete_destinations.return_value = mocked_baseCruiseSchema
    response = client_mocked_session_user.request(method="DELETE", url=f"{base_url}/remove_destinations/{cruise_id}", json=mock_depArrDelete)
    assert response.status_code == 200
    cruise_service.delete_destinations.assert_called_once()

@patch('routes.cruise_routes.cruise_service')
def test_remove_destinations_invalid_id(cruise_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    cruise_id = "string"
    response = client_mocked_session_user.request(method="DELETE", url=f"{base_url}/remove_destinations/{cruise_id}", json=mock_depArrDelete)
    assert response.status_code == 422
    cruise_service.delete_destinations.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_remove_destinations_invalid_body(cruise_service, client_mocked_session_user):
    """ Should return 422 Unprocessable Entity """
    response = client_mocked_session_user.request(method="DELETE", url=f"{base_url}/remove_destinations/{cruise_id}", json="mock_depArrDelete")
    assert response.status_code == 422
    cruise_service.delete_destinations.assert_not_called()

@patch('routes.cruise_routes.cruise_service')
def test_remove_destinations_invalid_response(cruise_service, client_mocked_session_user):
    """ Should raise ResponseValidationError """
    cruise_service.delete_destinations.return_value = mocked_cabinsListData
    with pytest.raises(ResponseValidationError):
        client_mocked_session_user.request(method="DELETE", url=f"{base_url}/remove_destinations/{cruise_id}", json=mock_depArrDelete)
    cruise_service.delete_destinations.assert_called_once()