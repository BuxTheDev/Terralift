import uuid
import secrets
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Response
from sqlalchemy.orm import Session
from database import get_db
from models.contract import Contract, ContractStatus
from models.deal import Deal, DealStatus
from schemas.contract import ContractCreate, ContractUpdate, ContractOut, ESignSubmit

router = APIRouter(prefix="/api/contracts", tags=["contracts"])

MAX_DOC_SIZE = 20 * 1024 * 1024  # 20 MB


def _sync_deal_status(deal: Deal, contract: Contract, db: Session):
    """Keep deal status in sync with its active contract status."""
    if contract.status == ContractStatus.under_contract:
        deal.status = DealStatus.under_contract
    elif contract.status == ContractStatus.assigned:
        deal.status = DealStatus.assigned
    elif contract.status == ContractStatus.closed:
        deal.status = DealStatus.closed
    elif contract.status == ContractStatus.cancelled:
        deal.status = DealStatus.available
    db.add(deal)


@router.post("", response_model=ContractOut)
def create_contract(contract: ContractCreate, db: Session = Depends(get_db)):
    deal = db.query(Deal).filter(Deal.id == contract.deal_id).first()
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")

    db_contract = Contract(id=str(uuid.uuid4()), **contract.model_dump())
    db.add(db_contract)
    _sync_deal_status(deal, db_contract, db)
    db.commit()
    db.refresh(db_contract)
    return db_contract


@router.get("", response_model=List[ContractOut])
def list_contracts(
    status: Optional[str] = None,
    deal_id: Optional[str] = None,
    buyer_id: Optional[str] = None,
    db: Session = Depends(get_db),
):
    q = db.query(Contract)
    if status:
        q = q.filter(Contract.status == status)
    if deal_id:
        q = q.filter(Contract.deal_id == deal_id)
    if buyer_id:
        q = q.filter(Contract.buyer_id == buyer_id)
    return q.order_by(Contract.created_at.desc()).all()


@router.get("/{contract_id}", response_model=ContractOut)
def get_contract(contract_id: str, db: Session = Depends(get_db)):
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    return contract


@router.patch("/{contract_id}", response_model=ContractOut)
def update_contract(contract_id: str, updates: ContractUpdate, db: Session = Depends(get_db)):
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    for field, value in updates.model_dump(exclude_none=True).items():
        setattr(contract, field, value)
    if updates.status:
        deal = db.query(Deal).filter(Deal.id == contract.deal_id).first()
        if deal:
            _sync_deal_status(deal, contract, db)
    db.commit()
    db.refresh(contract)
    return contract


@router.post("/{contract_id}/request-esign", response_model=ContractOut)
def request_esign(contract_id: str, db: Session = Depends(get_db)):
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    contract.seller_sign_token = secrets.token_urlsafe(32)
    contract.buyer_sign_token = secrets.token_urlsafe(32)
    contract.esign_requested_at = datetime.utcnow()
    db.commit()
    db.refresh(contract)
    return contract


@router.post("/{contract_id}/sign", response_model=ContractOut)
def sign_contract(contract_id: str, payload: ESignSubmit, db: Session = Depends(get_db)):
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    now = datetime.utcnow()
    if payload.signer == "seller":
        if contract.seller_sign_token != payload.token:
            raise HTTPException(status_code=400, detail="Invalid seller token")
        contract.seller_signed_at = now
    elif payload.signer == "buyer":
        if contract.buyer_sign_token != payload.token:
            raise HTTPException(status_code=400, detail="Invalid buyer token")
        contract.buyer_signed_at = now
    else:
        raise HTTPException(status_code=400, detail="signer must be 'seller' or 'buyer'")

    if contract.seller_signed_at and contract.buyer_signed_at:
        contract.status = ContractStatus.assigned
        deal = db.query(Deal).filter(Deal.id == contract.deal_id).first()
        if deal:
            _sync_deal_status(deal, contract, db)

    db.commit()
    db.refresh(contract)
    return contract


@router.post("/{contract_id}/document", response_model=ContractOut)
async def upload_document(contract_id: str, file: UploadFile = File(...), db: Session = Depends(get_db)):
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    content = await file.read()
    if len(content) > MAX_DOC_SIZE:
        raise HTTPException(status_code=413, detail="File exceeds 20 MB limit")
    contract.document_filename = file.filename
    contract.document_content_type = file.content_type
    contract.document_data = content
    db.commit()
    db.refresh(contract)
    return contract


@router.get("/{contract_id}/document")
def download_document(contract_id: str, db: Session = Depends(get_db)):
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract or not contract.document_data:
        raise HTTPException(status_code=404, detail="Document not found")
    return Response(
        content=contract.document_data,
        media_type=contract.document_content_type or "application/octet-stream",
        headers={"Content-Disposition": f'attachment; filename="{contract.document_filename}"'},
    )


@router.delete("/{contract_id}")
def delete_contract(contract_id: str, db: Session = Depends(get_db)):
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    db.delete(contract)
    db.commit()
    return {"ok": True}
