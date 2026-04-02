import enum
from sqlalchemy import Column, String, Float, Text, Enum as SAEnum, DateTime, ForeignKey, LargeBinary
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class ContractStatus(str, enum.Enum):
    under_contract = "under_contract"
    assigned = "assigned"
    closed = "closed"
    cancelled = "cancelled"


class Contract(Base):
    __tablename__ = "contracts"

    id = Column(String, primary_key=True)
    deal_id = Column(String, ForeignKey("deals.id"), nullable=False)
    buyer_id = Column(String, ForeignKey("buyers.id"), nullable=False)
    status = Column(SAEnum(ContractStatus), default=ContractStatus.under_contract, nullable=False)
    assignment_fee = Column(Float)
    purchase_price = Column(Float)
    closing_date = Column(String)
    notes = Column(Text)

    # Document storage
    document_filename = Column(String)
    document_content_type = Column(String)
    document_data = Column(LargeBinary)

    # E-sign fields
    esign_requested_at = Column(DateTime)
    seller_sign_token = Column(String)
    buyer_sign_token = Column(String)
    seller_signed_at = Column(DateTime)
    buyer_signed_at = Column(DateTime)

    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    deal = relationship("Deal", back_populates="contracts")
    buyer = relationship("Buyer", back_populates="contracts")
