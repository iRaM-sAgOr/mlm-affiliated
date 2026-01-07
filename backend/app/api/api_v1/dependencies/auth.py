from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.core import security
from app.core.config import settings
from app.db.session import get_db
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")


async def get_current_user(
    db: AsyncSession = Depends(get_db),
    token: str = Depends(oauth2_scheme)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = security.verify_token(token)
        user_id: int = int(payload.get("sub"))
        if user_id is None:
            raise credentials_exception
    except (JWTError, ValueError):
        raise credentials_exception
    
    # Get user from database
    result = await db.execute(
        text("SELECT * FROM users WHERE id = :user_id AND is_active = true"),
        {"user_id": user_id}
    )
    user_data = result.fetchone()
    
    if user_data is None:
        raise credentials_exception
    
    # Convert to User model
    user = User(
        id=user_data.id,
        email=user_data.email,
        hashed_password=user_data.hashed_password,
        full_name=user_data.full_name,
        role_id=user_data.role_id,
        is_active=user_data.is_active,
        is_superuser=user_data.is_superuser,
        is_verified=user_data.is_verified,
        referral_code=user_data.referral_code,
        recruited_by_id=user_data.recruited_by_id,
        total_selling_income=user_data.total_selling_income,
        total_override_income=user_data.total_override_income,
        total_paid_out=user_data.total_paid_out,
        created_at=user_data.created_at,
        updated_at=user_data.updated_at,
    )
    
    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user


async def get_admin_user(
    current_user: User = Depends(get_current_active_user),
) -> User:
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    return current_user


async def get_product_owner_user(
    current_user: User = Depends(get_current_active_user),
) -> User:
    # Check if user has product_owner role or is admin
    if not current_user.is_superuser:
        # This will be enhanced when we have role checking
        pass
    return current_user


async def get_marketer_user(
    current_user: User = Depends(get_current_active_user),
) -> User:
    # Check if user has marketer role or is admin
    if not current_user.is_superuser:
        # This will be enhanced when we have role checking
        pass
    return current_user