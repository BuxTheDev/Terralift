import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.buyer import Buyer
from schemas.buyer import BuyerCreate, BuyerUpdate, BuyerOut

router = APIRouter(prefix="/api/buyers", tags=["buyers"])


@router.post("", response_model=BuyerOut)
def create_buyer(buyer: BuyerCreate, db: Session = Depends(get_db)):
    db_buyer = Buyer(id=str(uuid.uuid4()), **buyer.model_dump())
    db.add(db_buyer)
    db.commit()
    db.refresh(db_buyer)
    return db_buyer


@router.get("", response_model=List[BuyerOut])
def list_buyers(db: Session = Depends(get_db)):
    return db.query(Buyer).order_by(Buyer.created_at.desc()).all()


@router.get("/{buyer_id}", response_model=BuyerOut)
def get_buyer(buyer_id: str, db: Session = Depends(get_db)):
    buyer = db.query(Buyer).filter(Buyer.id == buyer_id).first()
    if not buyer:
        raise HTTPException(status_code=404, detail="Buyer not found")
    return buyer


@router.patch("/{buyer_id}", response_model=BuyerOut)
def update_buyer(buyer_id: str, updates: BuyerUpdate, db: Session = Depends(get_db)):
    buyer = db.query(Buyer).filter(Buyer.id == buyer_id).first()
    if not buyer:
        raise HTTPException(status_code=404, detail="Buyer not found")
    for field, value in updates.model_dump(exclude_none=True).items():
        setattr(buyer, field, value)
    db.commit()
    db.refresh(buyer)
    return buyer


@router.delete("/{buyer_id}")
def delete_buyer(buyer_id: str, db: Session = Depends(get_db)):
    buyer = db.query(Buyer).filter(Buyer.id == buyer_id).first()
    if not buyer:
        raise HTTPException(status_code=404, detail="Buyer not found")
    db.delete(buyer)
    db.commit()
    return {"ok": True}
