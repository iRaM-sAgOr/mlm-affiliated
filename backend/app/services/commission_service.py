from typing import Optional, List, Dict, Any
from decimal import Decimal
import uuid

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.core.config import settings
from app.core.logger import logger


class CommissionService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def process_sale(
        self,
        order_id: str,
        product_id: int,
        marketer_id: int,
        sale_amount: Decimal,
        buyer_email: Optional[str] = None,
        buyer_ip: Optional[str] = None,
        affiliate_link: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Process a sale and calculate all commissions.
        This includes direct commission for the marketer and override commissions for upline.
        """
        try:
            # Get product details
            result = await self.db.execute(
                text("""
                    SELECT commission_percentage, direct_commission_percentage, owner_id
                    FROM products 
                    WHERE id = :product_id AND is_approved = true AND is_active = true
                """),
                {"product_id": product_id}
            )
            product = result.fetchone()
            
            if not product:
                raise ValueError("Product not found or not active")
            
            # Calculate commissions
            total_commission = sale_amount * (product.commission_percentage / 100)
            direct_commission = sale_amount * (product.direct_commission_percentage / 100)
            override_pool = total_commission - direct_commission
            platform_fee = total_commission * Decimal(str(settings.COMMISSION_PLATFORM_FEE))
            
            # Create sale record
            result = await self.db.execute(
                text("""
                    INSERT INTO sales (
                        order_id, product_id, marketer_id, sale_amount, currency,
                        direct_commission, override_commission_pool, platform_fee,
                        buyer_email, buyer_ip, affiliate_link, status, created_at
                    )
                    VALUES (
                        :order_id, :product_id, :marketer_id, :sale_amount, 'USD',
                        :direct_commission, :override_pool, :platform_fee,
                        :buyer_email, :buyer_ip, :affiliate_link, 'pending', NOW()
                    )
                    RETURNING id
                """),
                {
                    "order_id": order_id,
                    "product_id": product_id,
                    "marketer_id": marketer_id,
                    "sale_amount": sale_amount,
                    "direct_commission": direct_commission,
                    "override_pool": override_pool,
                    "platform_fee": platform_fee,
                    "buyer_email": buyer_email,
                    "buyer_ip": buyer_ip,
                    "affiliate_link": affiliate_link
                }
            )
            
            sale_id = result.scalar_one()
            
            # Create direct commission for the marketer
            await self._create_direct_commission(
                sale_id=sale_id,
                product_id=product_id,
                marketer_id=marketer_id,
                amount=direct_commission,
                percentage=product.direct_commission_percentage
            )
            
            # Create override commissions for upline
            await self._create_override_commissions(
                sale_id=sale_id,
                product_id=product_id,
                from_marketer_id=marketer_id,
                override_pool=override_pool
            )
            
            # Update user earnings
            await self._update_user_earnings(marketer_id, direct_commission, Decimal("0"))
            
            # Update product stats
            await self._update_product_stats(product_id, sale_amount, total_commission)
            
            await self.db.commit()
            
            logger.info(f"Sale processed successfully: {order_id}")
            
            return {
                "sale_id": sale_id,
                "direct_commission": float(direct_commission),
                "override_pool": float(override_pool),
                "platform_fee": float(platform_fee),
                "status": "processed"
            }
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Error processing sale: {str(e)}")
            raise
    
    async def _create_direct_commission(
        self,
        sale_id: int,
        product_id: int,
        marketer_id: int,
        amount: Decimal,
        percentage: Decimal
    ) -> None:
        """Create direct commission record"""
        await self.db.execute(
            text("""
                INSERT INTO commissions (
                    sale_id, product_id, marketer_id, commission_type,
                    amount, currency, percentage, status, created_at
                )
                VALUES (
                    :sale_id, :product_id, :marketer_id, 'direct',
                    :amount, 'USD', :percentage, 'pending', NOW()
                )
            """),
            {
                "sale_id": sale_id,
                "product_id": product_id,
                "marketer_id": marketer_id,
                "amount": amount,
                "percentage": percentage
            }
        )
    
    async def _create_override_commissions(
        self,
        sale_id: int,
        product_id: int,
        from_marketer_id: int,
        override_pool: Decimal
    ) -> None:
        """Create override commissions for upline users"""
        
        # Get upline users
        result = await self.db.execute(
            text("""
                SELECT u.id, mr.level
                FROM mlm_relationships mr
                JOIN users u ON mr.ancestor_id = u.id
                WHERE mr.descendant_id = :from_marketer_id
                AND mr.level <= :max_levels
                ORDER BY mr.level
            """),
            {
                "from_marketer_id": from_marketer_id,
                "max_levels": settings.MLM_MAX_DEPTH
            }
        )
        
        upline_users = result.fetchall()
        
        if not upline_users:
            return
        
        # Calculate override percentages
        total_override_percentage = sum(settings.MLM_OVERRIDE_PERCENTAGES[:len(upline_users)])
        
        # Distribute override pool among upline users
        for i, upline_user in enumerate(upline_users):
            level = upline_user.level
            percentage = settings.MLM_OVERRIDE_PERCENTAGES[level - 1]
            
            # Calculate commission amount for this level
            commission_amount = override_pool * (percentage / 100)
            
            if commission_amount > 0:
                # Create override commission
                await self.db.execute(
                    text("""
                        INSERT INTO commissions (
                            sale_id, product_id, marketer_id, commission_type,
                            amount, currency, percentage, from_marketer_id, level,
                            status, created_at
                        )
                        VALUES (
                            :sale_id, :product_id, :marketer_id, :commission_type,
                            :amount, 'USD', :percentage, :from_marketer_id, :level,
                            'pending', NOW()
                        )
                    """),
                    {
                        "sale_id": sale_id,
                        "product_id": product_id,
                        "marketer_id": upline_user.id,
                        "commission_type": f"override_l{level}",
                        "amount": commission_amount,
                        "percentage": percentage,
                        "from_marketer_id": from_marketer_id,
                        "level": level
                    }
                )
                
                # Update upline user's override income
                await self._update_user_earnings(upline_user.id, Decimal("0"), commission_amount)
    
    async def _update_user_earnings(
        self,
        user_id: int,
        selling_income: Decimal,
        override_income: Decimal
    ) -> None:
        """Update user's earnings"""
        await self.db.execute(
            text("""
                UPDATE users 
                SET 
                    total_selling_income = total_selling_income + :selling_income,
                    total_override_income = total_override_income + :override_income,
                    updated_at = NOW()
                WHERE id = :user_id
            """),
            {
                "user_id": user_id,
                "selling_income": selling_income,
                "override_income": override_income
            }
        )
    
    async def _update_product_stats(
        self,
        product_id: int,
        sale_amount: Decimal,
        commission_amount: Decimal
    ) -> None:
        """Update product statistics"""
        await self.db.execute(
            text("""
                UPDATE products 
                SET 
                    total_sales = total_sales + 1,
                    total_commission_paid = total_commission_paid + :commission_amount,
                    updated_at = NOW()
                WHERE id = :product_id
            """),
            {
                "product_id": product_id,
                "commission_amount": commission_amount
            }
        )
    
    async def confirm_sale(self, sale_id: int) -> bool:
        """
        Confirm a sale and approve commissions.
        This would typically be called after verifying the sale with the product owner.
        """
        try:
            # Update sale status
            await self.db.execute(
                text("""
                    UPDATE sales 
                    SET status = 'confirmed', confirmed_at = NOW(), updated_at = NOW()
                    WHERE id = :sale_id AND status = 'pending'
                """),
                {"sale_id": sale_id}
            )
            
            # Update commission status
            await self.db.execute(
                text("""
                    UPDATE commissions 
                    SET status = 'approved', approved_at = NOW(), updated_at = NOW()
                    WHERE sale_id = :sale_id AND status = 'pending'
                """),
                {"sale_id": sale_id}
            )
            
            await self.db.commit()
            logger.info(f"Sale confirmed: {sale_id}")
            return True
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Error confirming sale: {str(e)}")
            raise
    
    async def cancel_sale(self, sale_id: int) -> bool:
        """
        Cancel a sale and its commissions.
        """
        try:
            # Update sale status
            await self.db.execute(
                text("""
                    UPDATE sales 
                    SET status = 'cancelled', updated_at = NOW()
                    WHERE id = :sale_id AND status = 'pending'
                """),
                {"sale_id": sale_id}
            )
            
            # Cancel commissions
            await self.db.execute(
                text("""
                    UPDATE commissions 
                    SET status = 'cancelled', updated_at = NOW()
                    WHERE sale_id = :sale_id AND status = 'pending'
                """),
                {"sale_id": sale_id}
            )
            
            await self.db.commit()
            logger.info(f"Sale cancelled: {sale_id}")
            return True
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Error cancelling sale: {str(e)}")
            raise
    
    async def get_commission_summary(self, user_id: int) -> Dict[str, Any]:
        """Get commission summary for a user"""
        
        # Direct commissions
        result = await self.db.execute(
            text("""
                SELECT 
                    COUNT(*) as count,
                    COALESCE(SUM(amount), 0) as total
                FROM commissions 
                WHERE marketer_id = :user_id AND commission_type = 'direct'
                GROUP BY status
            """),
            {"user_id": user_id}
        )
        
        direct_stats = {}
        for row in result.fetchall():
            direct_stats[row.status] = {
                "count": row.count,
                "total": float(row.total)
            }
        
        # Override commissions by level
        result = await self.db.execute(
            text("""
                SELECT 
                    level,
                    status,
                    COUNT(*) as count,
                    COALESCE(SUM(amount), 0) as total
                FROM commissions 
                WHERE marketer_id = :user_id AND commission_type LIKE 'override_%'
                GROUP BY level, status
                ORDER BY level
            """),
            {"user_id": user_id}
        )
        
        override_by_level = {}
        for row in result.fetchall():
            if row.level not in override_by_level:
                override_by_level[row.level] = {}
            override_by_level[row.level][row.status] = {
                "count": row.count,
                "total": float(row.total)
            }
        
        return {
            "direct_commissions": direct_stats,
            "override_commissions": override_by_level
        }