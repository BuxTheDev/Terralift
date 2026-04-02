from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from models.deal import DealStatus


class DealBase(BaseModel):
    address: str
    city: str
    state: str
    zip_code: Optional[str] = None
    acres: Optional[float] = None
    asking_price: Optional[float] = None
    description: Optional[str] = None


class DealCreate(DealBase):
    pass


class DealUpdate(BaseModel):
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    acres: Optional[float] = None
    asking_price: Optional[float] = None
    status: Optional[DealStatus] = None
    description: Optional[str] = None


class DealOut(DealBase):
    id: str
    status: DealStatus
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
