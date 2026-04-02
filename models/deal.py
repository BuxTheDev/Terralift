import enum
from sqlalchemy import Column, String, Float, Text, Enum as SAEnum, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class DealStatus(str, enum.Enum):
    available = "available"
    under_contract = "under_contract"
    assigned = "assigned"
    closed = "closed"


class Deal(Base):
    __tablename__ = "deals"

    id = Column(String, primary_key=True)
    address = Column(String, nullable=False)
    city = Column(String, nullable=False)
    state = Column(String, nullable=False)
    zip_code = Column(String)
    acres = Column(Float)
    asking_price = Column(Float)
    status = Column(SAEnum(DealStatus), default=DealStatus.available, nullable=False)
    description = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    contracts = relationship("Contract", back_populates="deal")
