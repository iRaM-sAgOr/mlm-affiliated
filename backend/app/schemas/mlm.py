from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, ConfigDict
from decimal import Decimal


class MLMNode(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    user_id: int
    full_name: Optional[str] = None
    email: str
    avatar_url: Optional[str] = None
    referral_code: str
    level: int
    total_selling_income: Decimal = Decimal("0")
    total_override_income: Decimal = Decimal("0")
    direct_recruits_count: int = 0
    team_size: int = 0
    created_at: datetime
    
    children: List['MLMNode'] = []


class MLMTeamStats(BaseModel):
    total_team_size: int = 0
    direct_recruits: int = 0
    total_levels: int = 0
    
    # Earnings from team
    total_team_sales: Decimal = Decimal("0")
    total_override_earnings: Decimal = Decimal("0")
    
    # Team by levels
    level_distribution: dict = {}  # {level: count}
    level_earnings: dict = {}  # {level: earnings}


class MLMRelationshipCreate(BaseModel):
    ancestor_id: int
    descendant_id: int
    level: int


class RecruitmentRequest(BaseModel):
    referral_code: str  # Code of the recruiter


# Update forward references
MLMNode.model_rebuild()