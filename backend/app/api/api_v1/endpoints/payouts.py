from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from decimal import Decimal

from app import schemas
from app.api.api_v1.dependencies.auth import (
    get_current_active_user,
    get_admin_user,
    get_db
)
from app.core.config import settings
from app.models.user import User

router = APIRouter()


@router.get("/", response_model=List[schemas.payout.Payout])
async def get_payouts(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Get payouts for current user or all if admin.
    """
    if current_user.is_superuser:
        result = await db.execute(
            text("""
                SELECT p.*, u.full_name, u.email
                FROM payouts p
                JOIN users u ON p.user_id = u.id
                ORDER BY p.created_at DESC
                LIMIT :limit OFFSET :skip
            """),
            {"limit": limit, "skip": skip}
        )
    else:
        result = await db.execute(
            text("""
                SELECT p.*, u.full_name, u.email
                FROM payouts p
                JOIN users u ON p.user_id = u.id
                WHERE p.user_id = :user_id
                ORDER BY p.created_at DESC
                LIMIT :limit OFFSET :skip
            """),
            {"user_id": current_user.id, "limit": limit, "skip": skip}
        )
    
    payouts = result.fetchall()
    return [self._format_payout_with_details(p) for p in payouts]


@router.post("/request", response_model=schemas.payout.Payout)
async def request_payout(
    *,
    db: AsyncSession = Depends(get_db),
    payout_in: schemas.payout.PayoutCreate,
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Request a payout.
    """
    # Check if user has enough balance
    available_balance = current_user.total_selling_income + current_user.total_override_income - current_user.total_paid_out
    
    if available_balance < settings.MINIMUM_PAYOUT_THRESHOLD:
        raise HTTPException(
            status_code=400,
            detail=f"Minimum payout threshold is ${settings.MINIMUM_PAYOUT_THRESHOLD}"
        )
    
    if payout_in.total_amount > available_balance:
        raise HTTPException(
            status_code=400,
            detail="Insufficient balance"
        )
    
    # Calculate platform fee
    platform_fee = payout_in.total_amount * Decimal(str(settings.COMMISSION_PLATFORM_FEE))
    net_amount = payout_in.total_amount - platform_fee
    
    # Create payout record
    result = await db.execute(
        text("""
            INSERT INTO payouts (
                user_id, payout_method, payout_reference, total_amount,
                platform_fee, net_amount, currency, status, created_at
            )
            VALUES (
                :user_id, :payout_method, :payout_reference, :total_amount,
                :platform_fee, :net_amount, 'USD', 'pending', NOW()
            )
            RETURNING id
        """),
        {
            "user_id": current_user.id,
            "payout_method": payout_in.payout_method,
            "payout_reference": payout_in.payout_reference,
            "total_amount": payout_in.total_amount,
            "platform_fee": platform_fee,
            "net_amount": net_amount
        }
    )
    
    payout_id = result.scalar_one()
    await db.commit()
    
    # Get created payout
    result = await db.execute(
        text("""
            SELECT p.*, u.full_name, u.email
            FROM payouts p
            JOIN users u ON p.user_id = u.id
            WHERE p.id = :payout_id
        """),
        {"payout_id": payout_id}
    )
    
    payout = result.fetchone()
    return self._format_payout_with_details(payout)


@router.put("/{payout_id}/process", response_model=schemas.payout.Payout)
async def process_payout(
    *,
    payout_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_admin_user)
) -> Any:
    """
    Process a payout (admin only).
    """
    # Get payout
    result = await db.execute(
        text("SELECT * FROM payouts WHERE id = :payout_id"),
        {"payout_id": payout_id}
    )
    payout = result.fetchone()
    
    if not payout:
        raise HTTPException(
            status_code=404,
            detail="Payout not found"
        )
    
    if payout.status != "pending":
        raise HTTPException(
            status_code=400,
            detail="Payout is not in pending status"
        )
    
    # Update payout status
    await db.execute(
        text("""
            UPDATE payouts 
            SET status = 'processing', updated_at = NOW()
            WHERE id = :payout_id
        """),
        {"payout_id": payout_id}
    )
    await db.commit()
    
    # Return updated payout
    result = await db.execute(
        text("""
            SELECT p.*, u.full_name, u.email
            FROM payouts p
            JOIN users u ON p.user_id = u.id
            WHERE p.id = :payout_id
        """),
        {"payout_id": payout_id}
    )
    
    updated_payout = result.fetchone()
    return self._format_payout_with_details(updated_payout)


@router.put("/{payout_id}/complete", response_model=schemas.payout.Payout)
async def complete_payout(
    *,
    payout_id: int,
    transaction_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_admin_user)
) -> Any:
    """
    Complete a payout with transaction ID (admin only).
    """
    # Get payout
    result = await db.execute(
        text("SELECT * FROM payouts WHERE id = :payout_id"),
        {"payout_id": payout_id}
    )
    payout = result.fetchone()
    
    if not payout:
        raise HTTPException(
            status_code=404,
            detail="Payout not found"
        )
    
    if payout.status not in ["processing", "pending"]:
        raise HTTPException(
            status_code=400,
            detail="Payout cannot be completed"
        )
    
    # Update payout status and associate commissions
    await db.execute(
        text("""
            UPDATE payouts 
            SET status = 'completed', 
                payout_reference = :transaction_id,
                completed_at = NOW(),
                updated_at = NOW()
            WHERE id = :payout_id
        """),
        {"payout_id": payout_id, "transaction_id": transaction_id}
    )
    
    # Update user total paid out
    await db.execute(
        text("""
            UPDATE users 
            SET total_paid_out = total_paid_out + :amount
            WHERE id = :user_id
        """),
        {"user_id": payout.user_id, "amount": payout.total_amount}
    )
    
    # Mark commissions as paid
    await db.execute(
        text("""
            UPDATE commissions 
            SET payout_id = :payout_id,
                status = 'paid',
                paid_at = NOW(),
                updated_at = NOW()
            WHERE marketer_id = :user_id 
            AND status = 'approved'
            AND payout_id IS NULL
        """),
        {"payout_id": payout_id, "user_id": payout.user_id}
    )
    
    await db.commit()
    
    # Return updated payout
    result = await db.execute(
        text("""
            SELECT p.*, u.full_name, u.email
            FROM payouts p
            JOIN users u ON p.user_id = u.id
            WHERE p.id = :payout_id
        """),
        {"payout_id": payout_id}
    )
    
    updated_payout = result.fetchone()
    return self._format_payout_with_details(updated_payout)


@router.get("/my/balance", response_model=dict)
async def get_my_balance(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Get current balance for user.
    """
    total_earned = current_user.total_selling_income + current_user.total_override_income
    available_balance = total_earned - current_user.total_paid_out
    
    return {
        "total_earned": float(total_earned),
        "total_paid_out": float(current_user.total_paid_out),
        "available_balance": float(available_balance),
        "minimum_payout_threshold": float(settings.MINIMUM_PAYOUT_THRESHOLD)
    }


def _format_payout_with_details(self, payout) -> dict:
    """Format payout with details for response"""
    return {
        "id": payout.id,
        "user_id": payout.user_id,
        "payout_method": payout.payout_method,
        "payout_reference": payout.payout_reference,
        "total_amount": float(payout.total_amount),
        "platform_fee": float(payout.platform_fee),
        "net_amount": float(payout.net_amount),
        "currency": payout.currency,
        "status": payout.status,
        "initiated_at": payout.initiated_at.isoformat(),
        "completed_at": payout.completed_at.isoformat() if payout.completed_at else None,
        "created_at": payout.created_at.isoformat(),
        "updated_at": payout.updated_at.isoformat() if payout.updated_at else None,
        "user_name": payout.full_name,
        "user_email": payout.email
    }