from __future__ import annotations

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, ConfigDict
from decimal import Decimal


class SaleBase(BaseModel):
    order_id: str
    product_id: int
    sale_amount: Decimal
    currency: str = "USD"
    buyer_email: Optional[str] = None
    buyer_ip: Optional[str] = None


class SaleCreate(SaleBase):
    affiliate_link: Optional[str] = None


class SaleUpdate(BaseModel):
    status: Optional[str] = None  # pending, confirmed, cancelled, refunded


class SaleInDBBase(SaleBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    marketer_id: int
    direct_commission: Decimal
    override_commission_pool: Decimal
    platform_fee: Decimal
    status: str
    affiliate_link: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    confirmed_at: Optional[datetime] = None


class Sale(SaleInDBBase):
    pass


class SaleWithDetails(Sale):
    product: "Product"
    marketer: "UserPublic"