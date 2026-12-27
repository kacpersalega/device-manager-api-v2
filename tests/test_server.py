import pytest
from fastapi.testclient import TestClient

from server import main
from server.main import app

client = TestClient(app) # makes TestClient object, sort of fake browser


# every test starts with an empty device list
@pytest.fixture
def clean_db():
    main.devices.clear() 
    main.next_id = 1

def test_health(clean_db):
    response = client.get("/health")          
    assert response.status_code == 200 # working server should return HTTP200
    assert response.json() == {"status": "ok"} # working server should return status = ok

def test_create_device_returns_201(clean_db):
    response = client.post(
        "/devices",
        json={"serial": "SN-001", "model": "AX3000", "firmware": "1.0.0"},
    )
    assert response.status_code == 201
    assert response.json()["id"] == 1
    assert response.json()["status"] == "offline"

def test_short_serial_returns_422(clean_db):
    response = client.post(
        "/devices",
        json={"serial": "x", "model": "AX3000", "firmware": "1.0.0"},
    )
    assert response.status_code == 422