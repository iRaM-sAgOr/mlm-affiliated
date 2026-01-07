import uuid
from typing import Optional, List, Dict, Any
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.core.logger import logger
from app.schemas.product import ProductCreate, ProductUpdate


class ProductService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_product(self, product_id: int) -> Optional[Dict[str, Any]]:
        """Get product by ID"""
        result = await self.db.execute(
            text("""
                SELECT p.*, u.full_name as owner_name, u.email as owner_email
                FROM products p
                JOIN users u ON p.owner_id = u.id
                WHERE p.id = :product_id
            """),
            {"product_id": product_id}
        )
        product = result.fetchone()
        
        if not product:
            return None
        
        return self._format_product(product)
    
    async def get_approved_products(
        self,
        skip: int = 0,
        limit: int = 100,
        category: Optional[str] = None,
        search: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get approved and active products"""
        
        query = """
            SELECT p.*, u.full_name as owner_name, u.email as owner_email
            FROM products p
            JOIN users u ON p.owner_id = u.id
            WHERE p.is_approved = true AND p.is_active = true
        """
        
        params = {"skip": skip, "limit": limit}
        
        if search:
            query += " AND (p.name ILIKE :search OR p.description ILIKE :search)"
            params["search"] = f"%{search}%"
        
        query += " ORDER BY p.created_at DESC OFFSET :skip LIMIT :limit"
        
        result = await self.db.execute(text(query), params)
        products = result.fetchall()
        
        return [self._format_product(p) for p in products]
    
    async def get_products_by_owner(
        self,
        owner_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Get products by owner"""
        
        result = await self.db.execute(
            text("""
                SELECT p.*, u.full_name as owner_name, u.email as owner_email
                FROM products p
                JOIN users u ON p.owner_id = u.id
                WHERE p.owner_id = :owner_id
                ORDER BY p.created_at DESC
                OFFSET :skip LIMIT :limit
            """),
            {"owner_id": owner_id, "skip": skip, "limit": limit}
        )
        
        products = result.fetchall()
        return [self._format_product(p) for p in products]
    
    async def create_product(
        self,
        product_in: ProductCreate,
        owner_id: int
    ) -> Dict[str, Any]:
        """Create new product"""
        
        result = await self.db.execute(
            text("""
                INSERT INTO products (
                    name, description, price, currency, image_url, external_url,
                    commission_percentage, direct_commission_percentage,
                    owner_id, is_approved, is_active, created_at
                )
                VALUES (
                    :name, :description, :price, :currency, :image_url, :external_url,
                    :commission_percentage, :direct_commission_percentage,
                    :owner_id, false, true, NOW()
                )
                RETURNING id
            """),
            {
                "name": product_in.name,
                "description": product_in.description,
                "price": product_in.price,
                "currency": product_in.currency,
                "image_url": product_in.image_url,
                "external_url": product_in.external_url,
                "commission_percentage": product_in.commission_percentage,
                "direct_commission_percentage": product_in.direct_commission_percentage,
                "owner_id": owner_id
            }
        )
        
        product_id = result.scalar_one()
        await self.db.commit()
        
        # Return created product
        return await self.get_product(product_id)
    
    async def update_product(
        self,
        product_id: int,
        product_in: ProductUpdate
    ) -> Optional[Dict[str, Any]]:
        """Update product"""
        
        update_fields = {}
        if product_in.name is not None:
            update_fields["name"] = product_in.name
        if product_in.description is not None:
            update_fields["description"] = product_in.description
        if product_in.price is not None:
            update_fields["price"] = product_in.price
        if product_in.image_url is not None:
            update_fields["image_url"] = product_in.image_url
        if product_in.external_url is not None:
            update_fields["external_url"] = product_in.external_url
        if product_in.commission_percentage is not None:
            update_fields["commission_percentage"] = product_in.commission_percentage
        if product_in.direct_commission_percentage is not None:
            update_fields["direct_commission_percentage"] = product_in.direct_commission_percentage
        if product_in.is_active is not None:
            update_fields["is_active"] = product_in.is_active
        
        if not update_fields:
            return await self.get_product(product_id)
        
        # Build dynamic update query
        set_clauses = [f"{field} = :{field}" for field in update_fields.keys()]
        set_clauses.append("updated_at = NOW()")
        
        query = f"""
            UPDATE products 
            SET {', '.join(set_clauses)}
            WHERE id = :product_id
        """
        
        params = {**update_fields, "product_id": product_id}
        
        await self.db.execute(text(query), params)
        await self.db.commit()
        
        return await self.get_product(product_id)
    
    async def approve_product(self, product_id: int) -> Optional[Dict[str, Any]]:
        """Approve product"""
        
        await self.db.execute(
            text("""
                UPDATE products 
                SET is_approved = true, approved_at = NOW(), updated_at = NOW()
                WHERE id = :product_id
            """),
            {"product_id": product_id}
        )
        await self.db.commit()
        
        return await self.get_product(product_id)
    
    async def delete_product(self, product_id: int) -> bool:
        """Delete product (soft delete)"""
        
        await self.db.execute(
            text("""
                UPDATE products 
                SET is_active = false, updated_at = NOW()
                WHERE id = :product_id
            """),
            {"product_id": product_id}
        )
        await self.db.commit()
        
        return True
    
    async def create_affiliate_link(
        self,
        product_id: int,
        marketer_id: int,
        custom_slug: Optional[str] = None
    ) -> str:
        """Create affiliate link for product"""
        
        # Generate unique link code
        if custom_slug:
            link_code = custom_slug
        else:
            link_code = str(uuid.uuid4())[:12]
        
        # Check if link code already exists
        result = await self.db.execute(
            text("SELECT id FROM affiliate_links WHERE link_code = :link_code"),
            {"link_code": link_code}
        )
        
        if result.fetchone():
            raise ValueError("Custom slug already exists")
        
        # Create affiliate link
        await self.db.execute(
            text("""
                INSERT INTO affiliate_links (link_code, product_id, marketer_id, created_at)
                VALUES (:link_code, :product_id, :marketer_id, NOW())
            """),
            {
                "link_code": link_code,
                "product_id": product_id,
                "marketer_id": marketer_id
            }
        )
        await self.db.commit()
        
        return link_code
    
    def _format_product(self, product) -> Dict[str, Any]:
        """Format product data for response"""
        return {
            "id": product.id,
            "name": product.name,
            "description": product.description,
            "price": float(product.price),
            "currency": product.currency,
            "image_url": product.image_url,
            "external_url": product.external_url,
            "commission_percentage": float(product.commission_percentage),
            "direct_commission_percentage": float(product.direct_commission_percentage),
            "owner_id": product.owner_id,
            "owner_name": product.owner_name,
            "owner_email": product.owner_email,
            "is_approved": product.is_approved,
            "is_active": product.is_active,
            "total_sales": product.total_sales,
            "total_commission_paid": float(product.total_commission_paid),
            "created_at": product.created_at.isoformat(),
            "updated_at": product.updated_at.isoformat() if product.updated_at else None,
            "approved_at": product.approved_at.isoformat() if product.approved_at else None
        }