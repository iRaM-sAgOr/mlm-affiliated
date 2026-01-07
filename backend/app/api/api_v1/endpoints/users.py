from typing import Any, List, Optional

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
from app.services.user_service import UserService

router = APIRouter()


@router.get("/me", response_model=schemas.user.User)
async def read_current_user(
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Get current user.
    """
    return current_user


@router.put("/me", response_model=schemas.user.User)
async def update_current_user(
    *,
    db: AsyncSession = Depends(get_db),
    user_in: schemas.user.UserUpdate,
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Update current user.
    """
    user_service = UserService(db)
    user = await user_service.update(current_user.id, user_in)
    return user


@router.post("/me/password", response_model=schemas.user.User)
async def update_current_user_password(
    *,
    db: AsyncSession = Depends(get_db),
    password_in: schemas.user.UserPasswordUpdate,
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Update current user password.
    """
    user_service = UserService(db)
    
    if not user_service.authenticate(current_user.email, password_in.current_password):
        raise HTTPException(
            status_code=400,
            detail="Incorrect password"
        )
    
    await user_service.update_password(current_user, password_in.new_password)
    return current_user


@router.get("/", response_model=List[schemas.user.User])
async def read_users(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Retrieve users. Only for admins.
    """
    user_service = UserService(db)
    users = await user_service.get_multi(skip=skip, limit=limit)
    return users


@router.get("/{user_id}", response_model=schemas.user.User)
async def read_user_by_id(
    user_id: int,
    current_user: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Get a specific user by id. Only for admins.
    """
    user_service = UserService(db)
    user = await user_service.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    return user


@router.put("/{user_id}", response_model=schemas.user.User)
async def update_user(
    *,
    db: AsyncSession = Depends(get_db),
    user_id: int,
    user_in: schemas.user.UserUpdate,
    current_user: User = Depends(get_admin_user)
) -> Any:
    """
    Update a user. Only for admins.
    """
    user_service = UserService(db)
    user = await user_service.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    
    user = await user_service.update(user_id, user_in)
    return user


@router.delete("/{user_id}", response_model=schemas.user.User)
async def delete_user(
    *,
    db: AsyncSession = Depends(get_db),
    user_id: int,
    current_user: User = Depends(get_admin_user)
) -> Any:
    """
    Delete a user. Only for admins.
    """
    user_service = UserService(db)
    user = await user_service.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    
    # Soft delete by setting is_active to False
    await db.execute(
        text("UPDATE users SET is_active = false, updated_at = NOW() WHERE id = :user_id"),
        {"user_id": user_id}
    )
    await db.commit()
    
    return user


@router.get("/me/stats", response_model=dict)
async def get_user_stats(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Get current user's statistics.
    """
    # Get commission stats
    result = await db.execute(
        text("""
            SELECT 
                COUNT(*) as total_sales,
                COALESCE(SUM(direct_commission), 0) as total_direct_commission,
                COALESCE(SUM(override_commission_pool), 0) as total_override_pool
            FROM sales 
            WHERE marketer_id = :user_id AND status = 'confirmed'
        """),
        {"user_id": current_user.id}
    )
    sales_stats = result.fetchone()
    
    # Get override earnings
    result = await db.execute(
        text("""
            SELECT 
                COUNT(*) as total_override_commissions,
                COALESCE(SUM(amount), 0) as total_override_amount
            FROM commissions 
            WHERE marketer_id = :user_id AND commission_type LIKE 'override_%' AND status = 'paid'
        """),
        {"user_id": current_user.id}
    )
    override_stats = result.fetchone()
    
    # Get team size
    result = await db.execute(
        text("""
            SELECT COUNT(*) as team_size
            FROM mlm_relationships 
            WHERE ancestor_id = :user_id
        """),
        {"user_id": current_user.id}
    )
    team_stats = result.fetchone()
    
    return {
        "total_sales": sales_stats.total_sales if sales_stats else 0,
        "total_direct_commission": float(sales_stats.total_direct_commission) if sales_stats else 0,
        "total_override_earnings": float(override_stats.total_override_amount) if override_stats else 0,
        "team_size": team_stats.team_size if team_stats else 0,
        "total_selling_income": float(current_user.total_selling_income),
        "total_override_income": float(current_user.total_override_income),
        "total_paid_out": float(current_user.total_paid_out),
        "available_balance": float(current_user.total_selling_income + current_user.total_override_income - current_user.total_paid_out)
    }