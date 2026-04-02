from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class BuyerBase(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    buyer_type: Optional[str] = None
    notes: Optional[str] = None


class BuyerCreate(BuyerBase):
    pass


class BuyerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    buyer_type: Optional[str] = None
    notes: Optional[str] = None


class BuyerOut(BuyerBase):
    id: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
