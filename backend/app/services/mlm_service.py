from typing import Optional, List, Dict, Any
from decimal import Decimal
import uuid

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.core.config import settings
from app.core.logger import logger


class MLMService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def handle_recruitment(
        self,
        new_user_id: int,
        referral_code: str
    ) -> bool:
        """
        Handle MLM recruitment when a new user signs up with a referral code.
        Creates MLM relationships up to the configured depth.
        """
        try:
            # Get recruiter user by referral code
            result = await self.db.execute(
                text("SELECT id FROM users WHERE referral_code = :referral_code"),
                {"referral_code": referral_code}
            )
            recruiter = result.fetchone()
            
            if not recruiter:
                logger.warning(f"Invalid referral code: {referral_code}")
                return False
            
            recruiter_id = recruiter.id
            
            # Update new user's recruited_by_id
            await self.db.execute(
                text("UPDATE users SET recruited_by_id = :recruiter_id WHERE id = :new_user_id"),
                {"recruiter_id": recruiter_id, "new_user_id": new_user_id}
            )
            
            # Create direct relationship (level 1)
            await self.db.execute(
                text("""
                    INSERT INTO mlm_relationships (ancestor_id, descendant_id, level, created_at)
                    VALUES (:ancestor_id, :descendant_id, 1, NOW())
                """),
                {"ancestor_id": recruiter_id, "descendant_id": new_user_id}
            )
            
            # Get all ancestors of the recruiter (for indirect relationships)
            result = await self.db.execute(
                text("""
                    SELECT ancestor_id, level 
                    FROM mlm_relationships 
                    WHERE descendant_id = :recruiter_id
                    ORDER BY level
                """),
                {"recruiter_id": recruiter_id}
            )
            ancestors = result.fetchall()
            
            # Create indirect relationships
            for ancestor in ancestors:
                new_level = ancestor.level + 1
                if new_level <= settings.MLM_MAX_DEPTH:
                    await self.db.execute(
                        text("""
                            INSERT INTO mlm_relationships (ancestor_id, descendant_id, level, created_at)
                            VALUES (:ancestor_id, :descendant_id, :level, NOW())
                        """),
                        {
                            "ancestor_id": ancestor.ancestor_id,
                            "descendant_id": new_user_id,
                            "level": new_level
                        }
                    )
            
            await self.db.commit()
            logger.info(f"MLM recruitment successful: User {new_user_id} recruited by {recruiter_id}")
            return True
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Error handling MLM recruitment: {str(e)}")
            raise
    
    async def get_team_tree(
        self,
        user_id: int,
        max_depth: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Get MLM team tree for a user.
        """
        if max_depth is None:
            max_depth = settings.MLM_MAX_DEPTH
        
        # Get user info
        result = await self.db.execute(
            text("""
                SELECT id, full_name, email, referral_code, total_selling_income, 
                       total_override_income, created_at
                FROM users 
                WHERE id = :user_id
            """),
            {"user_id": user_id}
        )
        user = result.fetchone()
        
        if not user:
            return None
        
        # Build tree recursively
        tree = await self._build_tree_recursive(user_id, max_depth, 0)
        
        return tree
    
    async def _build_tree_recursive(
        self,
        user_id: int,
        max_depth: int,
        current_level: int
    ) -> Dict[str, Any]:
        """Recursively build MLM tree"""
        if current_level >= max_depth:
            return None
        
        # Get user info
        result = await self.db.execute(
            text("""
                SELECT id, full_name, email, referral_code, total_selling_income, 
                       total_override_income, created_at
                FROM users 
                WHERE id = :user_id
            """),
            {"user_id": user_id}
            )
        user = result.fetchone()
        
        if not user:
            return None
        
        # Get direct recruits
        result = await self.db.execute(
            text("""
                SELECT u.id, u.full_name, u.email, u.referral_code, 
                       u.total_selling_income, u.total_override_income, u.created_at
                FROM users u
                WHERE u.recruited_by_id = :user_id
                ORDER BY u.created_at
            """),
            {"user_id": user_id}
        )
        direct_recruits = result.fetchall()
        
        # Build children recursively
        children = []
        for recruit in direct_recruits:
            child_tree = await self._build_tree_recursive(
                recruit.id, max_depth, current_level + 1
            )
            if child_tree:
                children.append(child_tree)
        
        # Get team stats for this user
        team_stats = await self.get_team_stats(user_id)
        
        return {
            "user_id": user.id,
            "full_name": user.full_name,
            "email": user.email,
            "referral_code": user.referral_code,
            "total_selling_income": float(user.total_selling_income),
            "total_override_income": float(user.total_override_income),
            "created_at": user.created_at.isoformat(),
            "level": current_level,
            "direct_recruits_count": len(direct_recruits),
            "team_size": team_stats["total_team_size"],
            "children": children
        }
    
    async def get_team_stats(self, user_id: int) -> Dict[str, Any]:
        """Get team statistics for a user"""
        
        # Get team size and level distribution
        result = await self.db.execute(
            text("""
                SELECT level, COUNT(*) as count
                FROM mlm_relationships 
                WHERE ancestor_id = :user_id
                GROUP BY level
                ORDER BY level
            """),
            {"user_id": user_id}
        )
        level_distribution = {}
        total_team_size = 0
        
        for row in result.fetchall():
            level_distribution[row.level] = row.count
            total_team_size += row.count
        
        # Get direct recruits count
        result = await self.db.execute(
            text("""
                SELECT COUNT(*) as direct_recruits
                FROM users 
                WHERE recruited_by_id = :user_id
            """),
            {"user_id": user_id}
        )
        direct_recruits = result.scalar_one()
        
        # Get team earnings (override commissions)
        result = await self.db.execute(
            text("""
                SELECT 
                    c.level,
                    COALESCE(SUM(c.amount), 0) as total_override_earnings
                FROM commissions c
                WHERE c.marketer_id = :user_id 
                AND c.commission_type LIKE 'override_%'
                AND c.status = 'paid'
                GROUP BY c.level
                ORDER BY c.level
            """),
            {"user_id": user_id}
        )
        
        level_earnings = {}
        total_override_earnings = Decimal("0")
        
        for row in result.fetchall():
            level_earnings[row.level] = float(row.total_override_earnings)
            total_override_earnings += row.total_override_earnings
        
        return {
            "total_team_size": total_team_size,
            "direct_recruits": direct_recruits,
            "total_levels": len(level_distribution),
            "total_override_earnings": float(total_override_earnings),
            "level_distribution": level_distribution,
            "level_earnings": level_earnings
        }
    
    async def get_upline(self, user_id: int, max_levels: int = 5) -> List[Dict[str, Any]]:
        """Get upline users for a given user"""
        
        result = await self.db.execute(
            text("""
                SELECT u.id, u.full_name, u.email, u.referral_code, 
                       u.total_selling_income, u.total_override_income, 
                       mr.level, u.created_at
                FROM mlm_relationships mr
                JOIN users u ON mr.ancestor_id = u.id
                WHERE mr.descendant_id = :user_id AND mr.level <= :max_levels
                ORDER BY mr.level
            """),
            {"user_id": user_id, "max_levels": max_levels}
        )
        
        upline = []
        for row in result.fetchall():
            upline.append({
                "user_id": row.id,
                "full_name": row.full_name,
                "email": row.email,
                "referral_code": row.referral_code,
                "total_selling_income": float(row.total_selling_income),
                "total_override_income": float(row.total_override_income),
                "level": row.level,
                "created_at": row.created_at.isoformat()
            })
        
        return upline