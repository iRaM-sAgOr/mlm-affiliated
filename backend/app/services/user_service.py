import uuid
from typing import Optional
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text, select

from app.core.security import get_password_hash, verify_password
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate


class UserService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        result = await self.db.execute(
            text("SELECT * FROM users WHERE email = :email"),
            {"email": email}
        )
        user_data = result.fetchone()
        
        if user_data:
            return User(
                id=user_data.id,
                email=user_data.email,
                hashed_password=user_data.hashed_password,
                full_name=user_data.full_name,
                phone=user_data.phone,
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
        return None
    
    async def get_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        result = await self.db.execute(
            text("SELECT * FROM users WHERE id = :user_id"),
            {"user_id": user_id}
        )
        user_data = result.fetchone()
        
        if user_data:
            return User(
                id=user_data.id,
                email=user_data.email,
                hashed_password=user_data.hashed_password,
                full_name=user_data.full_name,
                phone=user_data.phone,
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
        return None
    
    async def authenticate(self, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password"""
        user = await self.get_by_email(email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user
    
    async def create(
        self,
        email: str,
        password: str,
        full_name: str,
        phone: Optional[str] = None,
        role_id: int = None,
        referral_code: Optional[str] = None
    ) -> User:
        """Create new user"""
        # Generate unique referral code
        user_referral_code = str(uuid.uuid4())[:8].upper()
        
        # Hash password
        hashed_password = get_password_hash(password)
        
        # Insert user
        result = await self.db.execute(
            text("""
                INSERT INTO users (
                    email, hashed_password, full_name, phone, role_id,
                    is_active, is_superuser, is_verified, referral_code,
                    recruited_by_id, total_selling_income, total_override_income,
                    total_paid_out, created_at
                )
                VALUES (
                    :email, :hashed_password, :full_name, :phone, :role_id,
                    true, false, false, :referral_code, null, 0, 0, 0, NOW()
                )
                RETURNING id
            """),
            {
                "email": email,
                "hashed_password": hashed_password,
                "full_name": full_name,
                "phone": phone,
                "role_id": role_id,
                "referral_code": user_referral_code,
            }
        )
        
        user_id = result.scalar_one()
        await self.db.commit()
        
        # Get the created user
        return await self.get_by_id(user_id)
    
    async def update(self, user_id: int, user_update: UserUpdate) -> Optional[User]:
        """Update user"""
        update_fields = {}
        if user_update.full_name is not None:
            update_fields["full_name"] = user_update.full_name
        if user_update.phone is not None:
            update_fields["phone"] = user_update.phone
        if user_update.bio is not None:
            update_fields["bio"] = user_update.bio
        if user_update.avatar_url is not None:
            update_fields["avatar_url"] = user_update.avatar_url
        if user_update.is_active is not None:
            update_fields["is_active"] = user_update.is_active
        
        if not update_fields:
            return await self.get_by_id(user_id)
        
        # Build dynamic update query
        set_clauses = [f"{field} = :{field}" for field in update_fields.keys()]
        set_clauses.append("updated_at = NOW()")
        
        query = f"""
            UPDATE users 
            SET {', '.join(set_clauses)}
            WHERE id = :user_id
        """
        
        params = {**update_fields, "user_id": user_id}
        
        await self.db.execute(text(query), params)
        await self.db.commit()
        
        return await self.get_by_id(user_id)
    
    async def update_password(self, user: User, new_password: str) -> None:
        """Update user password"""
        hashed_password = get_password_hash(new_password)
        
        await self.db.execute(
            text("UPDATE users SET hashed_password = :hashed_password, updated_at = NOW() WHERE id = :user_id"),
            {"hashed_password": hashed_password, "user_id": user.id}
        )
        await self.db.commit()
    
    async def get_multi(self, skip: int = 0, limit: int = 100) -> list:
        """Get multiple users with pagination"""
        result = await self.db.execute(
            text("SELECT * FROM users ORDER BY created_at DESC OFFSET :skip LIMIT :limit"),
            {"skip": skip, "limit": limit}
        )
        
        users = []
        for user_data in result.fetchall():
            users.append(User(
                id=user_data.id,
                email=user_data.email,
                hashed_password=user_data.hashed_password,
                full_name=user_data.full_name,
                phone=user_data.phone,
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
            ))
        
        return users