from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class DeviceCreate(BaseModel):
    name: str = Field(default="My Desktop")


class DeviceInitResponse(BaseModel):
    device_id: int
    pairing_code: str


class DevicePairRequest(BaseModel):
    pairing_code: str


class DeviceTokenResponse(BaseModel):
    device_id: int
    device_token: str


class TaskCreate(BaseModel):
    device_id: int
    description: str


class TaskResponse(BaseModel):
    id: int
    description: str
    status: str
    result: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class TaskUpdateStatus(BaseModel):
    status: str
    result: Optional[str] = None


class TasksListResponse(BaseModel):
    tasks: List[TaskResponse]