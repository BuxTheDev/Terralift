import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.deal import Deal
from schemas.deal import DealCreate, DealUpdate, DealOut

router = APIRouter(prefix="/api/deals", tags=["deals"])


@router.post("", response_model=DealOut)
def create_deal(deal: DealCreate, db: Session = Depends(get_db)):
    db_deal = Deal(id=str(uuid.uuid4()), **deal.model_dump())
    db.add(db_deal)
    db.commit()
    db.refresh(db_deal)
    return db_deal


@router.get("", response_model=List[DealOut])
def list_deals(status: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(Deal)
    if status:
        q = q.filter(Deal.status == status)
    return q.order_by(Deal.created_at.desc()).all()


@router.get("/{deal_id}", response_model=DealOut)
def get_deal(deal_id: str, db: Session = Depends(get_db)):
    deal = db.query(Deal).filter(Deal.id == deal_id).first()
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    return deal


@router.patch("/{deal_id}", response_model=DealOut)
def update_deal(deal_id: str, updates: DealUpdate, db: Session = Depends(get_db)):
    deal = db.query(Deal).filter(Deal.id == deal_id).first()
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    for field, value in updates.model_dump(exclude_none=True).items():
        setattr(deal, field, value)
    db.commit()
    db.refresh(deal)
    return deal


@router.delete("/{deal_id}")
def delete_deal(deal_id: str, db: Session = Depends(get_db)):
    deal = db.query(Deal).filter(Deal.id == deal_id).first()
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    db.delete(deal)
    db.commit()
    return {"ok": True}
