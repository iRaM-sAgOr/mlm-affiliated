#!/usr/bin/env python
"""
Seed initial products for the affiliate MLM platform
"""
import asyncio
import sys
sys.path.insert(0, '/app')

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.models import Product
from app.db.base import Base
from app.core.config import settings

async def seed_products():
    # Create async engine
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    
    # Create session factory
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Add sample products (with owner_id = 1, the admin)
    products_data = [
        {
            "name": "Premium Affiliate Bundle",
            "description": "Complete toolkit for affiliate marketing success",
            "price": 99.99,
            "commission_percentage": 15.0,
            "direct_commission_percentage": 12.0,
            "is_approved": True,
            "is_active": True,
            "external_url": "https://example.com/product/bundle",
            "owner_id": 1,
        },
        {
            "name": "Pro MLM Training Course",
            "description": "Advanced MLM strategies and team management",
            "price": 149.99,
            "commission_percentage": 20.0,
            "direct_commission_percentage": 15.0,
            "is_approved": True,
            "is_active": True,
            "external_url": "https://example.com/product/training",
            "owner_id": 1,
        },
        {
            "name": "Marketing Automation Suite",
            "description": "All-in-one marketing automation platform",
            "price": 299.99,
            "commission_percentage": 25.0,
            "direct_commission_percentage": 18.0,
            "is_approved": True,
            "is_active": True,
            "external_url": "https://example.com/product/automation",
            "owner_id": 1,
        },
        {
            "name": "Elite CRM System",
            "description": "Comprehensive CRM for affiliate networks",
            "price": 199.99,
            "commission_percentage": 18.0,
            "direct_commission_percentage": 14.0,
            "is_approved": True,
            "is_active": True,
            "external_url": "https://example.com/product/crm",
            "owner_id": 1,
        },
        {
            "name": "Social Media Masterclass",
            "description": "Master social media for affiliate promotion",
            "price": 79.99,
            "commission_percentage": 12.0,
            "direct_commission_percentage": 10.0,
            "is_approved": True,
            "is_active": True,
            "external_url": "https://example.com/product/social",
            "owner_id": 1,
        },
    ]
    
    async with async_session() as session:
        for product_data in products_data:
            # Check if product already exists
            existing = await session.execute(
                __import__('sqlalchemy').select(Product).where(Product.name == product_data['name'])
            )
            if not existing.scalars().first():
                product = Product(**product_data)
                session.add(product)
        
        await session.commit()
        print("✓ Products seeded successfully")

if __name__ == "__main__":
    asyncio.run(seed_products())
