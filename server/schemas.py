from enum import Enum

from pydantic import BaseModel, Field

# str makes each status behave like plain text
# inheritance from str and enum
class DeviceStatus(str, Enum):
    online = "online"
    offline = "offline"
    upgrading = "upgrading"

# a new device hasn't connected yet
class DeviceCreate(BaseModel):
    serial: str = Field(min_length=3, max_length=32)
    model: str = Field(min_length=1, max_length=50)
    firmware: str 
    status: DeviceStatus = DeviceStatus.offline # default state is offline

class DeviceResponse(DeviceCreate):
    id: int 


class DeviceUpdate(BaseModel):
    firmware: str | None = None # string or none, default = None
    status: DeviceStatus | None = None # DeviceStatus or none, default = None