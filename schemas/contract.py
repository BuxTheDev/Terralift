from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from models.contract import ContractStatus


class ContractBase(BaseModel):
    deal_id: str
    buyer_id: str
    assignment_fee: Optional[float] = None
    purchase_price: Optional[float] = None
    closing_date: Optional[str] = None
    notes: Optional[str] = None


class ContractCreate(ContractBase):
    pass


class ContractUpdate(BaseModel):
    status: Optional[ContractStatus] = None
    assignment_fee: Optional[float] = None
    purchase_price: Optional[float] = None
    closing_date: Optional[str] = None
    notes: Optional[str] = None


class ESignRequest(BaseModel):
    pass


class ESignSubmit(BaseModel):
    token: str
    signer: str  # "seller" or "buyer"


class ContractOut(ContractBase):
    id: str
    status: ContractStatus
    document_filename: Optional[str] = None
    esign_requested_at: Optional[datetime] = None
    seller_signed_at: Optional[datetime] = None
    buyer_signed_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
