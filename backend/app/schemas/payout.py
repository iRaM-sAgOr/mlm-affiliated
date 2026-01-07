from __future__ import annotations

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, ConfigDict
from decimal import Decimal


class PayoutBase(BaseModel):
    payout_method: str  # paypal, stripe, bank_transfer
    payout_reference: Optional[str] = None
    total_amount: Decimal
    net_amount: Decimal
    currency: str = "USD"
    notes: Optional[str] = None


class PayoutCreate(PayoutBase):
    user_id: int


class PayoutUpdate(BaseModel):
    status: Optional[str] = None  # pending, processing, completed, failed
    payout_reference: Optional[str] = None
    failure_reason: Optional[str] = None


class PayoutInDBBase(PayoutBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    user_id: int
    platform_fee: Decimal
    status: str
    initiated_at: datetime
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None


class Payout(PayoutInDBBase):
    pass


class PayoutWithDetails(Payout):
    user: "UserPublic"