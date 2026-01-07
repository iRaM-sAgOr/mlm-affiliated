from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base


class Commission(Base):
    __tablename__ = "commissions"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Commission details
    sale_id = Column(Integer, ForeignKey("sales.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    marketer_id = Column(Integer, ForeignKey("users.id"), nullable=False)  # Who earned this commission
    
    # Commission type and amount
    commission_type = Column(String(20), nullable=False)  # 'direct', 'override_l1', 'override_l2', etc.
    amount = Column(Numeric(15, 2), nullable=False)
    currency = Column(String(3), default="USD")
    percentage = Column(Numeric(5, 2), nullable=False)  # Percentage used for calculation
    
    # MLM hierarchy info
    from_marketer_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # Who generated the sale
    level = Column(Integer, nullable=True)  # Override level (1-5)
    
    # Status
    status = Column(String(20), default="pending")  # pending, approved, paid, cancelled
    approved_at = Column(DateTime(timezone=True))
    paid_at = Column(DateTime(timezone=True))
    
    # Payout tracking
    payout_id = Column(Integer, ForeignKey("payouts.id"), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    sale = relationship("Sale", back_populates="commissions")
    product = relationship("Product", back_populates="commissions")
    marketer = relationship("User", foreign_keys=[marketer_id], back_populates="commissions_received")
    payout = relationship("Payout", back_populates="commissions")