from fastapi import FastAPI, status, HTTPException
from server.schemas import DeviceCreate, DeviceResponse

app = FastAPI()

# temporary database
devices: dict[int, DeviceResponse] = {}
next_id = 1

# is server alive?
@app.get("/health")
def health():
    return {"status": "ok"}

# on success return 201 (CREATED) instead of generic 200
# DeviceCreate validates the request before the function runs
# response_model filters what is sent back
@app.post("/devices", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
def create_device(device: DeviceCreate):
    global next_id
    new_device = DeviceResponse(id=next_id, **device.model_dump()) # **device.model_dump() unpacks the dict into key=value pairs
    devices[next_id] = new_device
    next_id += 1
    return new_device

# on success return 200

@app.get("/devices/{device_id}", response_model=DeviceResponse)
def get_device(device_id: int):
    if devices.get(device_id) == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    else:
        return devices.get(device_id)
