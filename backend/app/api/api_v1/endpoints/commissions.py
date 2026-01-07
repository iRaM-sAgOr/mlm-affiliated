from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app import schemas
from app.api.api_v1.dependencies.auth import (
    get_current_active_user,
    get_admin_user,
    get_db
)
from app.models.user import User

router = APIRouter()


@router.get("/", response_model=List[schemas.commission.Commission])
async def get_commissions(
    skip: int = 0,
    limit: int = 100,
    commission_type: str = None,
    status_filter: str = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Get commissions for current user or all if admin.
    """
    if current_user.is_superuser:
        query = """
            SELECT c.*, p.name as product_name, 
                   u1.full_name as marketer_name, u2.full_name as from_marketer_name
            FROM commissions c
            JOIN products p ON c.product_id = p.id
            JOIN users u1 ON c.marketer_id = u1.id
            LEFT JOIN users u2 ON c.from_marketer_id = u2.id
            WHERE 1=1
        """
        params = {}
    else:
        query = """
            SELECT c.*, p.name as product_name, 
                   u1.full_name as marketer_name, u2.full_name as from_marketer_name
            FROM commissions c
            JOIN products p ON c.product_id = p.id
            JOIN users u1 ON c.marketer_id = u1.id
            LEFT JOIN users u2 ON c.from_marketer_id = u2.id
            WHERE c.marketer_id = :user_id
        """
        params = {"user_id": current_user.id}
    
    if commission_type:
        query += " AND c.commission_type = :commission_type"
        params["commission_type"] = commission_type
    
    if status_filter:
        query += " AND c.status = :status_filter"
        params["status_filter"] = status_filter
    
    query += " ORDER BY c.created_at DESC LIMIT :limit OFFSET :skip"
    params["limit"] = limit
    params["skip"] = skip
    
    result = await db.execute(text(query), params)
    commissions = result.fetchall()
    
    return [self._format_commission_with_details(c) for c in commissions]


@router.get("/summary", response_model=schemas.commission.CommissionSummary)
async def get_commission_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Get commission summary for current user.
    """
    # Direct commissions
    result = await db.execute(
        text("""
            SELECT 
                status,
                COUNT(*) as count,
                COALESCE(SUM(amount), 0) as total
            FROM commissions 
            WHERE marketer_id = :user_id AND commission_type = 'direct'
            GROUP BY status
        """),
        {"user_id": current_user.id}
    )
    
    direct_stats = {}
    total_direct = Decimal("0")
    for row in result.fetchall():
        direct_stats[row.status] = {
            "count": row.count,
            "total": float(row.total)
        }
        if row.status == "paid":
            total_direct += row.total
    
    # Override commissions by level
    result = await db.execute(
        text("""
            SELECT 
                level,
                status,
                COUNT(*) as count,
                COALESCE(SUM(amount), 0) as total
            FROM commissions 
            WHERE marketer_id = :user_id AND commission_type LIKE 'override_%'
            GROUP BY level, status
            ORDER BY level
        """),
        {"user_id": current_user.id}
    )
    
    override_by_level = {}
    total_override = Decimal("0")
    for row in result.fetchall():
        if row.level not in override_by_level:
            override_by_level[row.level] = {}
        override_by_level[row.level][row.status] = {
            "count": row.count,
            "total": float(row.total)
        }
        if row.status == "paid":
            total_override += row.total
    
    # Recent commissions
    result = await db.execute(
        text("""
            SELECT c.*, p.name as product_name
            FROM commissions c
            JOIN products p ON c.product_id = p.id
            WHERE c.marketer_id = :user_id
            ORDER BY c.created_at DESC
            LIMIT 10
        """),
        {"user_id": current_user.id}
    )
    
    recent_commissions = []
    for row in result.fetchall():
        recent_commissions.append({
            "id": row.id,
            "commission_type": row.commission_type,
            "amount": float(row.amount),
            "status": row.status,
            "product_name": row.product_name,
            "created_at": row.created_at.isoformat()
        })
    
    return schemas.commission.CommissionSummary(
        total_direct_commissions=float(total_direct),
        total_override_commissions=float(total_override),
        total_pending=float(direct_stats.get("pending", {}).get("total", 0) + sum(
            level.get("pending", {}).get("total", 0) 
            for level in override_by_level.values()
        )),
        total_approved=float(direct_stats.get("approved", {}).get("total", 0) + sum(
            level.get("approved", {}).get("total", 0) 
            for level in override_by_level.values()
        )),
        total_paid=float(total_direct + total_override),
        by_level=override_by_level,
        recent_commissions=recent_commissions
    )


def _format_commission_with_details(self, commission) -> dict:
    """Format commission with details for response"""
    return {
        "id": commission.id,
        "sale_id": commission.sale_id,
        "product_id": commission.product_id,
        "marketer_id": commission.marketer_id,
        "commission_type": commission.commission_type,
        "amount": float(commission.amount),
        "currency": commission.currency,
        "percentage": float(commission.percentage),
        "from_marketer_id": commission.from_marketer_id,
        "level": commission.level,
        "status": commission.status,
        "payout_id": commission.payout_id,
        "created_at": commission.created_at.isoformat(),
        "updated_at": commission.updated_at.isoformat() if commission.updated_at else None,
        "approved_at": commission.approved_at.isoformat() if commission.approved_at else None,
        "paid_at": commission.paid_at.isoformat() if commission.paid_at else None,
        "product_name": commission.product_name,
        "marketer_name": commission.marketer_name,
        "from_marketer_name": commission.from_marketer_name
    }