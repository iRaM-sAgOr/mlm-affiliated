from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app import schemas
from app.api.api_v1.dependencies.auth import (
    get_current_active_user,
    get_admin_user,
    get_db
)
from app.core.config import settings
from app.core.logger import logger
from app.models.user import User
from app.services.product_service import ProductService

router = APIRouter()


@router.get("/", response_model=List[schemas.product.ProductPublic])
async def get_products(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Get approved and active products.
    """
    product_service = ProductService(db)
    products = await product_service.get_approved_products(
        skip=skip,
        limit=limit,
        category=category,
        search=search
    )
    return products


@router.get("/{product_id}", response_model=schemas.product.ProductPublic)
async def get_product(
    product_id: int,
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Get specific product by ID.
    """
    product_service = ProductService(db)
    product = await product_service.get_product(product_id)
    
    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )
    
    return product


@router.post("/", response_model=schemas.product.Product)
async def create_product(
    *,
    db: AsyncSession = Depends(get_db),
    product_in: schemas.product.ProductCreate,
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Create new product. For product owners.
    """
    product_service = ProductService(db)
    product = await product_service.create_product(
        product_in=product_in,
        owner_id=current_user.id
    )
    return product


@router.put("/{product_id}", response_model=schemas.product.Product)
async def update_product(
    *,
    db: AsyncSession = Depends(get_db),
    product_id: int,
    product_in: schemas.product.ProductUpdate,
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Update product. Only product owner or admin.
    """
    product_service = ProductService(db)
    product = await product_service.get_product(product_id)
    
    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )
    
    # Check if user is owner or admin
    if product.owner_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=403,
            detail="Not enough permissions"
        )
    
    updated_product = await product_service.update_product(
        product_id=product_id,
        product_in=product_in
    )
    return updated_product


@router.delete("/{product_id}")
async def delete_product(
    *,
    db: AsyncSession = Depends(get_db),
    product_id: int,
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Delete product. Only product owner or admin.
    """
    product_service = ProductService(db)
    product = await product_service.get_product(product_id)
    
    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )
    
    # Check if user is owner or admin
    if product.owner_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=403,
            detail="Not enough permissions"
        )
    
    await product_service.delete_product(product_id)
    return {"message": "Product deleted successfully"}


@router.post("/{product_id}/approve", response_model=schemas.product.Product)
async def approve_product(
    *,
    db: AsyncSession = Depends(get_db),
    product_id: int,
    current_user: User = Depends(get_admin_user)
) -> Any:
    """
    Approve product. Only admin.
    """
    product_service = ProductService(db)
    product = await product_service.approve_product(product_id)
    
    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )
    
    return product


@router.post("/{product_id}/affiliate-link", response_model=dict)
async def create_affiliate_link(
    *,
    db: AsyncSession = Depends(get_db),
    product_id: int,
    link_in: schemas.product.AffiliateLinkCreate,
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Create affiliate link for product.
    """
    product_service = ProductService(db)
    
    # Check if product exists and is approved
    product = await product_service.get_product(product_id)
    if not product or not product.is_approved or not product.is_active:
        raise HTTPException(
            status_code=404,
            detail="Product not found or not available for promotion"
        )
    
    # Generate affiliate link
    affiliate_link = await product_service.create_affiliate_link(
        product_id=product_id,
        marketer_id=current_user.id,
        custom_slug=link_in.custom_slug
    )
    
    return {
        "affiliate_link": affiliate_link,
        "product_id": product_id,
        "marketer_id": current_user.id
    }


@router.get("/my/products", response_model=List[schemas.product.Product])
async def get_my_products(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Get products owned by current user.
    """
    product_service = ProductService(db)
    products = await product_service.get_products_by_owner(
        owner_id=current_user.id,
        skip=skip,
        limit=limit
    )
    return products


@router.get("/my/affiliate-links", response_model=List[dict])
async def get_my_affiliate_links(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """
    Get affiliate links created by current user.
    """
    # Get user's affiliate links with product info
    result = await db.execute(
        text("""
            SELECT 
                al.id, al.link_code, al.created_at,
                p.id as product_id, p.name as product_name, p.price,
                p.commission_percentage, p.direct_commission_percentage,
                COUNT(s.id) as total_clicks,
                COUNT(CASE WHEN s.status = 'confirmed' THEN 1 END) as total_sales
            FROM affiliate_links al
            JOIN products p ON al.product_id = p.id
            LEFT JOIN sales s ON al.link_code = s.affiliate_link
            WHERE al.marketer_id = :user_id
            GROUP BY al.id, al.link_code, al.created_at, 
                     p.id, p.name, p.price, p.commission_percentage, p.direct_commission_percentage
            ORDER BY al.created_at DESC
            LIMIT :limit OFFSET :skip
        """),
        {"user_id": current_user.id, "limit": limit, "skip": skip}
    )
    
    links = []
    for row in result.fetchall():
        links.append({
            "id": row.id,
            "link_code": row.link_code,
            "affiliate_url": f"{settings.PLATFORM_URL}/r/{row.link_code}",
            "product": {
                "id": row.product_id,
                "name": row.product_name,
                "price": float(row.price),
                "commission_percentage": float(row.commission_percentage),
                "direct_commission_percentage": float(row.direct_commission_percentage)
            },
            "total_clicks": row.total_clicks,
            "total_sales": row.total_sales,
            "created_at": row.created_at.isoformat()
        })
    
    return links