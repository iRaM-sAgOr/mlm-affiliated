from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import async_engine, AsyncSessionLocal
from app.db.base import Base
from app.core.config import settings
from app.core.security import get_password_hash
from app.models.user import User
from app.models.role import Role


async def init_db() -> None:
    """Initialize database with tables and default data"""
    # Create all tables
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Create default roles and super admin
    async with AsyncSessionLocal() as db:
        await create_default_roles(db)
        await create_super_admin(db)
        await db.commit()


async def create_default_roles(db: AsyncSession) -> None:
    """Create default roles if they don't exist"""
    roles = [
        {"name": "admin", "description": "Platform Administrator"},
        {"name": "product_owner", "description": "Product Owner"},
        {"name": "marketer", "description": "Affiliate Marketer"},
        {"name": "buyer", "description": "Customer/Buyer"},
    ]
    
    for role_data in roles:
        result = await db.execute(
            text("SELECT id FROM roles WHERE name = :name"),
            {"name": role_data["name"]}
        )
        if not result.scalar_one_or_none():
            await db.execute(
                text("""
                    INSERT INTO roles (name, description) 
                    VALUES (:name, :description)
                """),
                role_data
            )


async def create_super_admin(db: AsyncSession) -> None:
    """Create super admin user if doesn't exist"""
    result = await db.execute(
        text("SELECT id FROM users WHERE email = :email"),
        {"email": settings.FIRST_SUPERUSER_EMAIL}
    )
    
    if not result.scalar_one_or_none():
        # Get admin role ID
        role_result = await db.execute(
            text("SELECT id FROM roles WHERE name = 'admin'"),
        )
        admin_role_id = role_result.scalar_one()
        
        # Create super admin
        await db.execute(
            text("""
                INSERT INTO users (
                    email, hashed_password, full_name, is_active, 
                    is_superuser, role_id
                ) 
                VALUES (:email, :hashed_password, :full_name, :is_active, 
                        :is_superuser, :role_id)
            """),
            {
                "email": settings.FIRST_SUPERUSER_EMAIL,
                "hashed_password": get_password_hash(settings.FIRST_SUPERUSER_PASSWORD),
                "full_name": "Platform Administrator",
                "is_active": True,
                "is_superuser": True,
                "role_id": admin_role_id,
            }
        )