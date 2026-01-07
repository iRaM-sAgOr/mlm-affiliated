from __future__ import annotations

from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, ConfigDict, HttpUrl
from decimal import Decimal


class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: Decimal
    currency: str = "USD"
    image_url: Optional[str] = None
    external_url: str  # Buy link on owner's website
    commission_percentage: Decimal  # Total commission budget
    direct_commission_percentage: Decimal  # Direct sales commission


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[Decimal] = None
    image_url: Optional[str] = None
    external_url: Optional[str] = None
    commission_percentage: Optional[Decimal] = None
    direct_commission_percentage: Optional[Decimal] = None
    is_active: Optional[bool] = None


class ProductApproval(BaseModel):
    is_approved: bool
    approved_at: Optional[datetime] = None


class ProductInDBBase(ProductBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    owner_id: int
    is_approved: bool
    is_active: bool
    total_sales: int = 0
    total_commission_paid: Decimal = Decimal("0")
    created_at: datetime
    updated_at: Optional[datetime] = None
    approved_at: Optional[datetime] = None


class Product(ProductInDBBase):
    pass


class ProductWithOwner(Product):
    owner: "UserPublic"


class ProductPublic(ProductInDBBase):
    owner_name: Optional[str] = None
    affiliate_link: Optional[str] = None


class AffiliateLinkCreate(BaseModel):
    product_id: int
    custom_slug: Optional[str] = None