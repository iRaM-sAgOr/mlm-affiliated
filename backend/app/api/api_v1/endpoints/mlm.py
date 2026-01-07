from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import schemas
from app.api.api_v1.dependencies.auth import (
    get_current_active_user,
    get_db
)
from app.core.config import settings
from app.core.logger import logger
from app.models.user import User
from app.services.mlm_service import MLMService

router = APIRouter()


@router.get("/team/tree", response_model=schemas.mlm.MLMNode)
async def get_team_tree(
    max_depth: Optional[int] = 5,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Get MLM team tree for current user.
    """
    mlm_service = MLMService(db)
    tree = await mlm_service.get_team_tree(current_user.id, max_depth)
    
    if not tree:
        # Return empty tree structure
        return schemas.mlm.MLMNode(
            user_id=current_user.id,
            full_name=current_user.full_name,
            email=current_user.email,
            referral_code=current_user.referral_code,
            level=0,
            total_selling_income=current_user.total_selling_income,
            total_override_income=current_user.total_override_income,
            direct_recruits_count=0,
            team_size=0,
            created_at=current_user.created_at,
            children=[]
        )
    
    return tree


@router.get("/team/stats", response_model=schemas.mlm.MLMTeamStats)
async def get_team_stats(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Get MLM team statistics for current user.
    """
    mlm_service = MLMService(db)
    stats = await mlm_service.get_team_stats(current_user.id)
    
    return schemas.mlm.MLMTeamStats(**stats)


@router.get("/upline", response_model=List[schemas.mlm.MLMNode])
async def get_upline(
    max_levels: Optional[int] = 5,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Get upline users for current user.
    """
    mlm_service = MLMService(db)
    upline = await mlm_service.get_upline(current_user.id, max_levels)
    
    # Convert to MLMNode schema
    nodes = []
    for user_data in upline:
        nodes.append(schemas.mlm.MLMNode(
            user_id=user_data["user_id"],
            full_name=user_data["full_name"],
            email=user_data["email"],
            referral_code=user_data["referral_code"],
            level=user_data["level"],
            total_selling_income=user_data["total_selling_income"],
            total_override_income=user_data["total_override_income"],
            direct_recruits_count=0,  # Not needed for upline
            team_size=0,  # Not needed for upline
            created_at=user_data["created_at"],
            children=[]
        ))
    
    return nodes


@router.get("/referral-link")
async def get_referral_link(
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Get referral link for current user.
    """
    return {
        "referral_code": current_user.referral_code,
        "referral_url": f"{settings.PLATFORM_URL}/register?ref={current_user.referral_code}"
    }


@router.get("/team/sales")
async def get_team_sales(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Get sales from team members.
    """
    # Get team member IDs
    result = await db.execute(
        text("""
            SELECT descendant_id 
            FROM mlm_relationships 
            WHERE ancestor_id = :user_id
            LIMIT :limit OFFSET :skip
        """),
        {"user_id": current_user.id, "limit": limit, "skip": skip}
    )
    
    team_member_ids = [row.descendant_id for row in result.fetchall()]
    
    if not team_member_ids:
        return {
            "total": 0,
            "sales": []
        }
    
    # Get sales from team members
    result = await db.execute(
        text("""
            SELECT 
                s.id, s.order_id, s.sale_amount, s.direct_commission,
                s.created_at, s.status,
                p.name as product_name,
                u.full_name as marketer_name
            FROM sales s
            JOIN products p ON s.product_id = p.id
            JOIN users u ON s.marketer_id = u.id
            WHERE s.marketer_id = ANY(:team_member_ids)
            ORDER BY s.created_at DESC
        """),
        {"team_member_ids": team_member_ids}
    )
    
    sales = []
    for row in result.fetchall():
        sales.append({
            "id": row.id,
            "order_id": row.order_id,
            "sale_amount": float(row.sale_amount),
            "direct_commission": float(row.direct_commission),
            "created_at": row.created_at.isoformat(),
            "status": row.status,
            "product_name": row.product_name,
            "marketer_name": row.marketer_name
        })
    
    return {
        "total": len(sales),
        "sales": sales
    }


@router.get("/leaderboard")
async def get_leaderboard(
    category: str = "sales",  # sales, recruits, earnings
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Get leaderboard for different categories.
    """
    if category == "sales":
        result = await db.execute(
            text("""
                SELECT 
                    u.id, u.full_name, u.email, u.avatar_url,
                    COUNT(s.id) as total_sales,
                    COALESCE(SUM(s.sale_amount), 0) as total_volume
                FROM users u
                LEFT JOIN sales s ON u.id = s.marketer_id AND s.status = 'confirmed'
                GROUP BY u.id, u.full_name, u.email, u.avatar_url
                ORDER BY total_sales DESC
                LIMIT :limit
            """),
            {"limit": limit}
        )
        
        leaderboard = []
        for row in result.fetchall():
            leaderboard.append({
                "user_id": row.id,
                "full_name": row.full_name,
                "email": row.email,
                "avatar_url": row.avatar_url,
                "total_sales": row.total_sales,
                "total_volume": float(row.total_volume)
            })
    
    elif category == "recruits":
        result = await db.execute(
            text("""
                SELECT 
                    u.id, u.full_name, u.email, u.avatar_url,
                    COUNT(u2.id) as total_recruits,
                    COUNT(mr.descendant_id) as total_team_size
                FROM users u
                LEFT JOIN users u2 ON u.id = u2.recruited_by_id
                LEFT JOIN mlm_relationships mr ON u.id = mr.ancestor_id
                GROUP BY u.id, u.full_name, u.email, u.avatar_url
                ORDER BY total_recruits DESC
                LIMIT :limit
            """),
            {"limit": limit}
        )
        
        leaderboard = []
        for row in result.fetchall():
            leaderboard.append({
                "user_id": row.id,
                "full_name": row.full_name,
                "email": row.email,
                "avatar_url": row.avatar_url,
                "total_recruits": row.total_recruits,
                "total_team_size": row.total_team_size
            })
    
    elif category == "earnings":
        result = await db.execute(
            text("""
                SELECT 
                    u.id, u.full_name, u.email, u.avatar_url,
                    COALESCE(SUM(c.amount), 0) as total_earnings
                FROM users u
                LEFT JOIN commissions c ON u.id = c.marketer_id AND c.status = 'paid'
                GROUP BY u.id, u.full_name, u.email, u.avatar_url
                ORDER BY total_earnings DESC
                LIMIT :limit
            """),
            {"limit": limit}
        )
        
        leaderboard = []
        for row in result.fetchall():
            leaderboard.append({
                "user_id": row.id,
                "full_name": row.full_name,
                "email": row.email,
                "avatar_url": row.avatar_url,
                "total_earnings": float(row.total_earnings)
            })
    
    else:
        raise HTTPException(
            status_code=400,
            detail="Invalid category. Use 'sales', 'recruits', or 'earnings'"
        )
    
    return {
        "category": category,
        "leaderboard": leaderboard
    }