from __future__ import annotations

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, ConfigDict
from decimal import Decimal


class CommissionBase(BaseModel):
    sale_id: int
    product_id: int
    marketer_id: int
    commission_type: str  # 'direct', 'override_l1', 'override_l2', etc.
    amount: Decimal
    currency: str = "USD"
    percentage: Decimal


class CommissionInDBBase(CommissionBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    from_marketer_id: Optional[int] = None
    level: Optional[int] = None
    status: str  # pending, approved, paid, cancelled
    payout_id: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    approved_at: Optional[datetime] = None
    paid_at: Optional[datetime] = None


class Commission(CommissionInDBBase):
    pass


class CommissionWithDetails(Commission):
    product: "Product"
    marketer: "UserPublic"
    from_marketer: Optional["UserPublic"] = None


class CommissionSummary(BaseModel):
    total_direct_commissions: Decimal = Decimal("0")
    total_override_commissions: Decimal = Decimal("0")
    total_pending: Decimal = Decimal("0")
    total_approved: Decimal = Decimal("0")
    total_paid: Decimal = Decimal("0")
    
    by_level: dict = {}  # Override commissions by level
    recent_commissions: list = []