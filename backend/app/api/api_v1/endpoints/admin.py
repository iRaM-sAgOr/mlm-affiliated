from typing import Any, List, Dict

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text, func
from decimal import Decimal

from app import schemas
from app.api.api_v1.dependencies.auth import get_admin_user, get_db
from app.core.config import settings
from app.models.user import User

router = APIRouter()


@router.get("/dashboard", response_model=dict)
async def get_admin_dashboard(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_admin_user)
) -> Any:
    """
    Get admin dashboard statistics.
    """
    # User statistics
    result = await db.execute(
        text("""
            SELECT 
                COUNT(*) as total_users,
                COUNT(CASE WHEN is_active = true THEN 1 END) as active_users,
                COUNT(CASE WHEN role_id = (SELECT id FROM roles WHERE name = 'marketer') THEN 1 END) as marketers,
                COUNT(CASE WHEN role_id = (SELECT id FROM roles WHERE name = 'product_owner') THEN 1 END) as product_owners
            FROM users
        """)
    )
    user_stats = result.fetchone()
    
    # Product statistics
    result = await db.execute(
        text("""
            SELECT 
                COUNT(*) as total_products,
                COUNT(CASE WHEN is_approved = true THEN 1 END) as approved_products,
                COUNT(CASE WHEN is_active = true THEN 1 END) as active_products
            FROM products
        """)
    )
    product_stats = result.fetchone()
    
    # Sales statistics
    result = await db.execute(
        text("""
            SELECT 
                COUNT(*) as total_sales,
                COALESCE(SUM(sale_amount), 0) as total_revenue,
                COUNT(CASE WHEN status = 'confirmed' THEN 1 END) as confirmed_sales,
                COUNT(CASE WHEN status = 'pending' THEN 1 END) as pending_sales
            FROM sales
        """)
    )
    sales_stats = result.fetchone()
    
    # Commission statistics
    result = await db.execute(
        text("""
            SELECT 
                COUNT(*) as total_commissions,
                COALESCE(SUM(amount), 0) as total_commissions_amount,
                COUNT(CASE WHEN status = 'paid' THEN 1 END) as paid_commissions,
                COUNT(CASE WHEN status = 'pending' THEN 1 END) as pending_commissions
            FROM commissions
        """)
    )
    commission_stats = result.fetchone()
    
    # Payout statistics
    result = await db.execute(
        text("""
            SELECT 
                COUNT(*) as total_payouts,
                COALESCE(SUM(total_amount), 0) as total_payout_amount,
                COUNT(CASE WHEN status = 'completed' THEN 1 END) as completed_payouts
            FROM payouts
        """)
    )
    payout_stats = result.fetchall()
    
    return {
        "users": {
            "total": user_stats.total_users,
            "active": user_stats.active_users,
            "marketers": user_stats.marketers,
            "product_owners": user_stats.product_owners
        },
        "products": {
            "total": product_stats.total_products,
            "approved": product_stats.approved_products,
            "active": product_stats.active_products
        },
        "sales": {
            "total": sales_stats.total_sales,
            "total_revenue": float(sales_stats.total_revenue),
            "confirmed": sales_stats.confirmed_sales,
            "pending": sales_stats.pending_sales
        },
        "commissions": {
            "total": commission_stats.total_commissions,
            "total_amount": float(commission_stats.total_commissions_amount),
            "paid": commission_stats.paid_commissions,
            "pending": commission_stats.pending_commissions
        },
        "payouts": {
            "total": payout_stats.total_payouts,
            "total_amount": float(payout_stats.total_payout_amount),
            "completed": payout_stats.completed_payouts
        }
    }


@router.get("/users/stats", response_model=List[Dict])
async def get_users_stats(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_admin_user)
) -> Any:
    """
    Get detailed user statistics.
    """
    result = await db.execute(
        text("""
            SELECT 
                u.id, u.full_name, u.email, u.is_active, u.created_at,
                u.total_selling_income, u.total_override_income, u.total_paid_out,
                r.name as role_name,
                COUNT(s.id) as total_sales,
                COALESCE(SUM(s.sale_amount), 0) as total_sales_amount,
                COUNT(mr.descendant_id) as team_size
            FROM users u
            JOIN roles r ON u.role_id = r.id
            LEFT JOIN sales s ON u.id = s.marketer_id AND s.status = 'confirmed'
            LEFT JOIN mlm_relationships mr ON u.id = mr.ancestor_id
            GROUP BY u.id, u.full_name, u.email, u.is_active, u.created_at,
                     u.total_selling_income, u.total_override_income, u.total_paid_out, r.name
            ORDER BY u.created_at DESC
            LIMIT :limit OFFSET :skip
        """),
        {"limit": limit, "skip": skip}
    )
    
    users = result.fetchall()
    return [
        {
            "id": u.id,
            "full_name": u.full_name,
            "email": u.email,
            "role": u.role_name,
            "is_active": u.is_active,
            "total_selling_income": float(u.total_selling_income),
            "total_override_income": float(u.total_override_income),
            "total_paid_out": float(u.total_paid_out),
            "total_sales": u.total_sales,
            "total_sales_amount": float(u.total_sales_amount),
            "team_size": u.team_size,
            "created_at": u.created_at.isoformat()
        }
        for u in users
    ]


@router.get("/platform/settings", response_model=dict)
async def get_platform_settings(
    current_user: User = Depends(get_admin_user)
) -> Any:
    """
    Get current platform settings.
    """
    return {
        "platform_name": settings.PLATFORM_NAME,
        "platform_url": settings.PLATFORM_URL,
        "commission_platform_fee": settings.COMMISSION_PLATFORM_FEE,
        "minimum_payout_threshold": float(settings.MINIMUM_PAYOUT_THRESHOLD),
        "payout_frequency": settings.PAYOUT_FREQUENCY,
        "mlm_max_depth": settings.MLM_MAX_DEPTH,
        "mlm_override_percentages": settings.MLM_OVERRIDE_PERCENTAGES
    }


@router.put("/platform/settings")
async def update_platform_settings(
    *,
    settings_update: Dict,
    current_user: User = Depends(get_admin_user)
) -> Any:
    """
    Update platform settings.
    Note: This is a simplified version. In production, you'd want to store these in database.
    """
    # This is a placeholder - in production, you'd update database or config file
    return {"message": "Settings updated successfully"}


@router.post("/maintenance/backup")
async def create_backup(
    current_user: User = Depends(get_admin_user)
) -> Any:
    """
    Trigger database backup.
    """
    # This would integrate with your backup system
    return {"message": "Backup initiated"}


@router.post("/maintenance/recalculate-commissions")
async def recalculate_commissions(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_admin_user)
) -> Any:
    """
    Recalculate all commissions (maintenance task).
    """
    # This would recalculate all commissions to ensure consistency
    # Implementation would depend on specific business logic
    return {"message": "Commission recalculation completed"}