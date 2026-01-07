from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base


class AffiliateLink(Base):
    __tablename__ = "affiliate_links"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Link details
    link_code = Column(String(100), unique=True, index=True, nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    marketer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Optional custom parameters
    custom_campaign = Column(String(255))
    custom_source = Column(String(255))
    custom_medium = Column(String(255))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    product = relationship("Product", back_populates="affiliate_links")
    marketer = relationship("User", back_populates="affiliate_links")