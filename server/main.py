from fastapi import FastAPI, status, HTTPException
from server.schemas import DeviceCreate, DeviceResponse, DeviceUpdate, DeviceStatus

app = FastAPI()

# temporary database, data is lost on restart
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
    
    # serial must be unique
    for existing in devices.values():
        if existing.serial == device.serial:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Serial already exists")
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

@app.delete("/devices/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_device(device_id: int):
    if devices.get(device_id) == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    else:
        del devices[device_id]


@app.patch("/devices/{device_id}", response_model=DeviceResponse)
def update_device(device_id: int, data: DeviceUpdate):
    device = devices.get(device_id)
    if device == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")

    changes = data.model_dump(exclude_unset=True) # only changes that rly took place
    updated = device.model_copy(update=changes)
    devices[device_id] = updated
    return updated

# optional filter, e.g. /devices?status=online
@app.get("/devices", response_model=list[DeviceResponse])
def list_devices(status: DeviceStatus | None = None):
    correct_devices = []
    if status == None:
        return list(devices.values())
    else:
        for device in devices.values():
            if device.status == status:
                correct_devices.append(device)

    return correct_devices

