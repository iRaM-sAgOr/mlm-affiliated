from datetime import timedelta
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app import schemas
from app.api.api_v1.dependencies.auth import get_current_active_user
from app.core import security
from app.core.config import settings
from app.core.logger import logger
from app.db.session import get_db
from app.models.user import User
from app.services.user_service import UserService
from app.services.mlm_service import MLMService

router = APIRouter()


@router.post("/login", response_model=schemas.auth.Token)
async def login(
    db: AsyncSession = Depends(get_db),
    form_data: OAuth2PasswordRequestForm = Depends()
) -> Any:
    """
    OAuth2 compatible token login, get an access token for future requests
    """
    user_service = UserService(db)
    user = await user_service.authenticate(
        email=form_data.username,
        password=form_data.password
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    elif not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = security.create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )
    
    # Update last login
    await db.execute(
        text("UPDATE users SET last_login = NOW() WHERE id = :user_id"),
        {"user_id": user.id}
    )
    await db.commit()
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@router.post("/register", response_model=schemas.user.User)
async def register(
    *,
    db: AsyncSession = Depends(get_db),
    user_in: schemas.auth.UserRegister
) -> Any:
    """
    Create new user.
    """
    user_service = UserService(db)
    mlm_service = MLMService(db)
    
    # Check if user already exists
    user = await user_service.get_by_email(email=user_in.email)
    if user:
        raise HTTPException(
            status_code=400,
            detail="A user with this email already exists."
        )
    
    # Get marketer role ID
    result = await db.execute(
        text("SELECT id FROM roles WHERE name = 'marketer'")
    )
    marketer_role_id = result.scalar_one()
    
    # Create user
    user = await user_service.create(
        email=user_in.email,
        password=user_in.password,
        full_name=user_in.full_name,
        phone=user_in.phone,
        role_id=marketer_role_id,
        referral_code=user_in.referral_code
    )
    
    # Handle MLM recruitment if referral code provided
    if user_in.referral_code:
        await mlm_service.handle_recruitment(
            new_user_id=user.id,
            referral_code=user_in.referral_code
        )
    
    return user


@router.get("/me", response_model=schemas.user.User)
async def read_current_user(
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Get current user.
    """
    return current_user


@router.post("/password-reset-request")
async def request_password_reset(
    *,
    db: AsyncSession = Depends(get_db),
    email_in: schemas.auth.PasswordResetRequest
) -> Any:
    """
    Request password reset.
    """
    user_service = UserService(db)
    user = await user_service.get_by_email(email=email_in.email)
    
    if not user:
        # Don't reveal if user exists or not
        return {"message": "If the email exists, a reset link will be sent."}
    
    # Generate reset token and send email (implement email sending)
    reset_token = security.generate_password_reset_token(email_in.email)
    
    # TODO: Send email with reset token
    logger.info(f"Password reset token for {email_in.email}: {reset_token}")
    
    return {"message": "If the email exists, a reset link will be sent."}


@router.post("/password-reset")
async def reset_password(
    *,
    db: AsyncSession = Depends(get_db),
    reset_in: schemas.auth.PasswordReset
) -> Any:
    """
    Reset password.
    """
    email = security.verify_password_reset_token(reset_in.token)
    if not email:
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired reset token"
        )
    
    user_service = UserService(db)
    user = await user_service.get_by_email(email=email)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    
    await user_service.update_password(user=user, new_password=reset_in.new_password)
    
    return {"message": "Password updated successfully"}