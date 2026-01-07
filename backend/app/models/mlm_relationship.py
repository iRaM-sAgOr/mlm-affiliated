from sqlalchemy import Column, Integer, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base


class MLMRelationship(Base):
    __tablename__ = "mlm_relationships"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # MLM hierarchy
    ancestor_id = Column(Integer, ForeignKey("users.id"), nullable=False)  # Upline marketer
    descendant_id = Column(Integer, ForeignKey("users.id"), nullable=False)  # Downline marketer
    
    # Relationship depth
    level = Column(Integer, nullable=False)  # 1 = direct recruit, 2 = grand-recruit, etc.
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Constraints
    __table_args__ = (
        UniqueConstraint('ancestor_id', 'descendant_id', name='unique_relationship'),
    )
    
    # Relationships
    ancestor = relationship("User", foreign_keys=[ancestor_id])
    descendant = relationship("User", foreign_keys=[descendant_id])