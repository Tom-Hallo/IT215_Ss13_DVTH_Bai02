from pydantic import BaseModel, Field, field_validator
from typing import Optional, Any

class BoardingSlotBase(BaseModel):
    slot_number: str = Field(..., max_length=50)
    room_size: str
    price_per_day: float = Field(..., gt=0)
    status: str = "VACANT"

    @field_validator("room_size")
    @classmethod
    def validate_room_size(cls, v: str) -> str:
        upper_v = v.upper()
        if upper_v not in ["SMALL", "MEDIUM", "LARGE"]:
            raise ValueError("room_size chỉ được nhận một trong các giá trị: SMALL, MEDIUM, LARGE")
        return upper_v

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str) -> str:
        upper_v = v.upper()
        if upper_v not in ["VACANT", "OCCUPIED"]:
            raise ValueError("status chỉ được nhận một trong các giá trị: VACANT, OCCUPIED")
        return upper_v

class BoardingSlotCreate(BoardingSlotBase):
    pass

class BoardingSlotUpdate(BaseModel):
    slot_number: Optional[str] = Field(None, max_length=50)
    room_size: Optional[str] = None
    price_per_day: Optional[float] = Field(None, gt=0)
    status: Optional[str] = None

    @field_validator("room_size")
    @classmethod
    def validate_room_size(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            upper_v = v.upper()
            if upper_v not in ["SMALL", "MEDIUM", "LARGE"]:
                raise ValueError("room_size chỉ được nhận một trong các giá trị: SMALL, MEDIUM, LARGE")
            return upper_v
        return v

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            upper_v = v.upper()
            if upper_v not in ["VACANT", "OCCUPIED"]:
                raise ValueError("status chỉ được nhận một trong các giá trị: VACANT, OCCUPIED")
            return upper_v
        return v

class BoardingSlotResponse(BoardingSlotBase):
    id: int

    class Config:
        from_attributes = True

class StandardResponse(BaseModel):
    statusCode: int
    message: str
    error: Optional[str]
    data: Any
    path: str
    timestamp: str