from pydantic import BaseModel, Field

class ParkingSlotCreate(BaseModel):
    slot_code: int
    zone_name: str = Field(..., min_length=3)
    max_weight: int = Field(..., gt=0)
    is_available: bool = True

class ParkingSlotResponse(BaseModel):
    id: int
    slot_code: str
    zone_name: str
    max_weight: int
    is_available: bool

    model_config = {
        "from_attributes": True
    }