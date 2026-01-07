from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base


class Payout(Base):
    __tablename__ = "payouts"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Payout details
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    payout_method = Column(String(50), nullable=False)  # paypal, stripe, bank_transfer
    payout_reference = Column(String(100))  # Transaction ID from payment processor
    
    # Amounts
    total_amount = Column(Numeric(15, 2), nullable=False)
    platform_fee = Column(Numeric(15, 2), default=0.0)
    net_amount = Column(Numeric(15, 2), nullable=False)
    currency = Column(String(3), default="USD")
    
    # Status
    status = Column(String(20), default="pending")  # pending, processing, completed, failed
    initiated_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))
    
    # Notes
    notes = Column(Text)
    failure_reason = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="payouts")
    commissions = relationship("Commission", back_populates="payout")