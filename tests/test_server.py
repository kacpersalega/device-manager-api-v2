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

def test_get_device_returns_200(clean_db):
    # prepare: add device
    client.post(
        "/devices",
        json={"serial": "SN-001", "model": "AX3000", "firmware": "1.0.0"},
    )

    # get the device
    response = client.get("/devices/1")

    assert response.status_code == 200
    assert response.json()["serial"] == "SN-001"

def test_get_missing_device_returns_404(clean_db):

    # get the missing device
    response = client.get("/devices/41")

    # should return 404
    assert response.status_code == 404

def test_duplicate_serial_returns_409(clean_db):
    data = {"serial": "SN-001", "model": "AX3000", "firmware": "1.0.0"}
    client.post("/devices", json=data)
    response = client.post("/devices", json=data)
    assert response.status_code == 409

def test_delete_device_returns_204(clean_db):
    data = {"serial": "SN-001", "model": "AX3000", "firmware": "1.0.0"}
    client.post("/devices", json=data)

    del_response = client.delete("/devices/1")
    get_response = client.get("/devices/1")
    
    assert del_response.status_code == 204
    assert get_response.status_code == 404

def test_patch_changes_only_given_fields(clean_db):
    data = {"serial": "SN-001", "model": "AX3000", "firmware": "1.0.0"}
    client.post("/devices", json=data)
    patch_data = {"status": "upgrading"}

    patch_response = client.patch("/devices/1", json=patch_data)
    get_response = client.get("/devices/1")

    assert patch_response.status_code == 200
    assert get_response.json()["status"] == "upgrading"
    assert patch_response.json()["firmware"] == "1.0.0"

def test_list_devices(clean_db):
    data1 = {"serial": "SN-001", "model": "AX3000", "firmware": "1.0.0"}
    data2 = {"serial": "SN-002", "model": "AX3000", "firmware": "1.0.1"}
    client.post("/devices", json=data1)
    client.post("/devices", json=data2)

    response = client.get("/devices")

    assert response.status_code == 200
    assert len(response.json()) == 2

def test_filter_by_status(clean_db):
    data1 = {"serial": "SN-001", "model": "AX3000", "firmware": "1.0.0", "status":"online"}
    data2 = {"serial": "SN-002", "model": "AX3000", "firmware": "1.0.1"}
    client.post("/devices", json=data1)
    client.post("/devices", json=data2)

    response = client.get("/devices?status=online")

    assert len(response.json()) == 1
    assert response.json()[0]["serial"] == "SN-001"

def test_update_null_status(clean_db):
    data = {"serial": "SN-001", "model": "AX3000", "firmware": "1.0.0", "status":"online"}
    client.post("/devices", json=data)

    response = client.patch("/devices/1", json={"status": None})

    assert response.status_code == 422