from sqlalchemy import Column, Integer, String, Text, Numeric, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base


class Product(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Basic product info
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    price = Column(Numeric(15, 2), nullable=False)
    currency = Column(String(3), default="USD")
    
    # Media
    image_url = Column(String(500))
    external_url = Column(String(500), nullable=False)  # Buy link on owner's website
    
    # Commission settings
    commission_percentage = Column(Numeric(5, 2), nullable=False)  # Total commission budget
    direct_commission_percentage = Column(Numeric(5, 2), nullable=False)  # Direct sales commission
    
    # Status and approval
    is_approved = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    
    # Owner
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Tracking
    total_sales = Column(Integer, default=0)
    total_commission_paid = Column(Numeric(15, 2), default=0.0)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    approved_at = Column(DateTime(timezone=True))
    
    # Relationships
    owner = relationship("User", back_populates="products")
    sales = relationship("Sale", back_populates="product")
    commissions = relationship("Commission", back_populates="product")
    affiliate_links = relationship("AffiliateLink", back_populates="product")