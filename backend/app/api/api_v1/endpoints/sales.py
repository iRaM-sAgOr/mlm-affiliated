from datetime import datetime
from typing import Any, List
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app import schemas
from app.api.api_v1.dependencies.auth import (
    get_current_active_user,
    get_admin_user,
    get_db
)
from app.core.logger import logger
from app.models.user import User
from app.services.commission_service import CommissionService

router = APIRouter()


@router.post("/", response_model=dict)
async def create_sale(
    *,
    db: AsyncSession = Depends(get_db),
    sale_in: schemas.sale.SaleCreate,
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Create a new sale (typically called by tracking system).
    """
    commission_service = CommissionService(db)
    
    # If affiliate link is provided, get marketer from it
    marketer_id = current_user.id
    if sale_in.affiliate_link:
        # Extract link code from affiliate link
        link_code = sale_in.affiliate_link.split('/')[-1]
        result = await db.execute(
            text("SELECT marketer_id FROM affiliate_links WHERE link_code = :link_code"),
            {"link_code": link_code}
        )
        link_data = result.fetchone()
        if link_data:
            marketer_id = link_data.marketer_id
    
    # Generate unique order ID if not provided
    order_id = sale_in.order_id or f"ORD-{datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:8]}"
    
    # Process sale and calculate commissions
    result = await commission_service.process_sale(
        order_id=order_id,
        product_id=sale_in.product_id,
        marketer_id=marketer_id,
        sale_amount=sale_in.sale_amount,
        buyer_email=sale_in.buyer_email,
        buyer_ip=sale_in.buyer_ip,
        affiliate_link=sale_in.affiliate_link
    )
    
    return result


@router.get("/", response_model=List[schemas.sale.Sale])
async def get_sales(
    skip: int = 0,
    limit: int = 100,
    status_filter: str = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Get sales for current user or all sales if admin.
    """
    if current_user.is_superuser:
        # Admin can see all sales
        result = await db.execute(
            text("""
                SELECT s.*, p.name as product_name, u.full_name as marketer_name
                FROM sales s
                JOIN products p ON s.product_id = p.id
                JOIN users u ON s.marketer_id = u.id
                WHERE :status_filter IS NULL OR s.status = :status_filter
                ORDER BY s.created_at DESC
                LIMIT :limit OFFSET :skip
            """),
            {
                "status_filter": status_filter,
                "limit": limit,
                "skip": skip
            }
        )
    else:
        # Regular users can only see their own sales
        result = await db.execute(
            text("""
                SELECT s.*, p.name as product_name, u.full_name as marketer_name
                FROM sales s
                JOIN products p ON s.product_id = p.id
                JOIN users u ON s.marketer_id = u.id
                WHERE s.marketer_id = :user_id
                AND (:status_filter IS NULL OR s.status = :status_filter)
                ORDER BY s.created_at DESC
                LIMIT :limit OFFSET :skip
            """),
            {
                "user_id": current_user.id,
                "status_filter": status_filter,
                "limit": limit,
                "skip": skip
            }
        )
    
    sales = result.fetchall()
    return [self._format_sale_with_details(s) for s in sales]


@router.get("/{sale_id}", response_model=schemas.sale.Sale)
async def get_sale(
    sale_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Get specific sale by ID.
    """
    result = await db.execute(
        text("""
            SELECT s.*, p.name as product_name, u.full_name as marketer_name
            FROM sales s
            JOIN products p ON s.product_id = p.id
            JOIN users u ON s.marketer_id = u.id
            WHERE s.id = :sale_id
        """),
        {"sale_id": sale_id}
    )
    sale = result.fetchone()
    
    if not sale:
        raise HTTPException(
            status_code=404,
            detail="Sale not found"
        )
    
    # Check permissions
    if not current_user.is_superuser and sale.marketer_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Not enough permissions"
        )
    
    return self._format_sale_with_details(sale)


@router.put("/{sale_id}/confirm", response_model=schemas.sale.Sale)
async def confirm_sale(
    *,
    sale_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_admin_user)
) -> Any:
    """
    Confirm a sale (admin only).
    """
    commission_service = CommissionService(db)
    success = await commission_service.confirm_sale(sale_id)
    
    if not success:
        raise HTTPException(
            status_code=404,
            detail="Sale not found or cannot be confirmed"
        )
    
    return {"message": "Sale confirmed successfully"}


@router.put("/{sale_id}/cancel", response_model=schemas.sale.Sale)
async def cancel_sale(
    *,
    sale_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_admin_user)
) -> Any:
    """
    Cancel a sale (admin only).
    """
    commission_service = CommissionService(db)
    success = await commission_service.cancel_sale(sale_id)
    
    if not success:
        raise HTTPException(
            status_code=404,
            detail="Sale not found or cannot be cancelled"
        )
    
    return {"message": "Sale cancelled successfully"}


@router.get("/my/sales", response_model=List[schemas.sale.Sale])
async def get_my_sales(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Get sales made by current user.
    """
    result = await db.execute(
        text("""
            SELECT s.*, p.name as product_name, u.full_name as marketer_name
            FROM sales s
            JOIN products p ON s.product_id = p.id
            JOIN users u ON s.marketer_id = u.id
            WHERE s.marketer_id = :user_id
            ORDER BY s.created_at DESC
            LIMIT :limit OFFSET :skip
        """),
        {
            "user_id": current_user.id,
            "limit": limit,
            "skip": skip
        }
    )
    
    sales = result.fetchall()
    return [self._format_sale_with_details(s) for s in sales]


@router.get("/my/earnings", response_model=dict)
async def get_my_earnings(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Get earnings summary for current user.
    """
    commission_service = CommissionService(db)
    summary = await commission_service.get_commission_summary(current_user.id)
    
    return summary


def _format_sale_with_details(self, sale) -> dict:
    """Format sale with details for response"""
    return {
        "id": sale.id,
        "order_id": sale.order_id,
        "product_id": sale.product_id,
        "marketer_id": sale.marketer_id,
        "sale_amount": float(sale.sale_amount),
        "currency": sale.currency,
        "direct_commission": float(sale.direct_commission),
        "override_commission_pool": float(sale.override_commission_pool),
        "platform_fee": float(sale.platform_fee),
        "status": sale.status,
        "affiliate_link": sale.affiliate_link,
        "buyer_email": sale.buyer_email,
        "buyer_ip": sale.buyer_ip,
        "created_at": sale.created_at.isoformat(),
        "updated_at": sale.updated_at.isoformat() if sale.updated_at else None,
        "confirmed_at": sale.confirmed_at.isoformat() if sale.confirmed_at else None,
        "product_name": sale.product_name,
        "marketer_name": sale.marketer_name
    }