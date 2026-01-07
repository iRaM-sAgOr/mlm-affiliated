from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    
    # Profile information
    phone = Column(String(20))
    avatar_url = Column(String(500))
    bio = Column(Text)
    
    # Role and status
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=False)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=False)
    
    # MLM specific fields
    referral_code = Column(String(50), unique=True, index=True)
    recruited_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Earnings tracking
    total_selling_income = Column(Numeric(15, 2), default=0.0)
    total_override_income = Column(Numeric(15, 2), default=0.0)
    total_paid_out = Column(Numeric(15, 2), default=0.0)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True))
    
    # Relationships
    role = relationship("Role", back_populates="users")
    recruited_by = relationship("User", remote_side=[id])
    products = relationship("Product", back_populates="owner")
    sales = relationship("Sale", back_populates="marketer")
    commissions_received = relationship("Commission", foreign_keys="Commission.marketer_id", back_populates="marketer")
    payouts = relationship("Payout", back_populates="user")
    affiliate_links = relationship("AffiliateLink", back_populates="marketer")