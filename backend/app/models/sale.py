from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base


class Sale(Base):
    __tablename__ = "sales"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Transaction details
    order_id = Column(String(100), unique=True, index=True, nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    marketer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Sale information
    sale_amount = Column(Numeric(15, 2), nullable=False)
    currency = Column(String(3), default="USD")
    
    # Commission details
    direct_commission = Column(Numeric(15, 2), nullable=False)
    override_commission_pool = Column(Numeric(15, 2), nullable=False)
    platform_fee = Column(Numeric(15, 2), nullable=False)
    
    # Tracking
    affiliate_link = Column(String(500))
    buyer_email = Column(String(255))
    buyer_ip = Column(String(45))
    
    # Status
    status = Column(String(20), default="pending")  # pending, confirmed, cancelled, refunded
    confirmed_at = Column(DateTime(timezone=True))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    product = relationship("Product", back_populates="sales")
    marketer = relationship("User", back_populates="sales")
    commissions = relationship("Commission", back_populates="sale")