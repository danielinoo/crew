from fastapi.testclient import TestClient
from fastapi import FastAPI, status
from datetime import datetime
from unittest.mock import patch
from uuid import uuid4
from schema.all_schemas import BaseShipSchema, CruiseListData

app = FastAPI()
client = TestClient(app)

cruiseListData_example = [CruiseListData(
    id=uuid4(),
    name_cruise="Mediterranean Escape",
    date_start=datetime(2025, 7, 1, 15, 0),
    date_end=datetime(2025, 7, 8, 9, 0),
    type_cruise="Luna di miele tradizionale",
    img_url="https://example.com/images/mediterranean-cruise.jpg",
    is_enabled=True,
    itinerary_id=uuid4(),
    name_itinerary="Italy to Greece",
    ship=BaseShipSchema(
        id=uuid4(),
        name_ship="Ocean Dream",
        gradoconf="1",
        is_enabled=True
    ),
    lowest_price=1299.99,
    highest_price=3499.99
)]

def test_get_cruise_list():
    with patch("service.CruiseService.get_cruise_list", return_value=cruiseListData_example):
        response = client.get("/api/v0/cruise")
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == [item.model_dump() for item in cruiseListData_example]

def test_get_cruise_list_empty():
    with patch("routes.cruise_routes.cruise_service.get_cruise_list", return_value=[]):
        response = client.get("/cruise")
        assert response.status_code == 200
        




"""
def test_response_field_types():
    def is_valid_uuid(value):
        try:
            uuid.UUID(str(value))
            return True
        except ValueError:
            return False
    with patch("routes.cruise_routes.cruise_service.get_cruise_list", return_value=cruiseListData_example):
        response = client.get("/cruise")
        assert response.status_code == 200
        data = response.json()
        for item in data:
            assert is_valid_uuid(item["id"])
            assert is_valid_uuid(item["itinerary_id"])
            assert is_valid_uuid(item["ship"]["id"])
"""