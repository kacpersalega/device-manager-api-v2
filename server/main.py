from fastapi import FastAPI, status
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