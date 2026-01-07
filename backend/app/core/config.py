from typing import List, Union
from pydantic import AnyHttpUrl, validator
from pydantic_settings import BaseSettings
import secrets


class Settings(BaseSettings):
    PROJECT_NAME: str = "Affiliate MLM Platform"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Security
    SECRET_KEY: str = secrets.token_urlsafe(32)
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # CORS
    BACKEND_CORS_ORIGINS: List[str] = []
    
    @validator("BACKEND_CORS_ORIGINS", pre=True)
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, list):
            return v
        return v
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://affiliate:affiliate123@localhost:5432/affiliate_platform"
    
    # Neo4j Graph Database
    NEO4J_URI: str = "bolt://localhost:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str = "affiliate123"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    
    # Payment Processing
    STRIPE_SECRET_KEY: str = ""
    STRIPE_WEBHOOK_SECRET: str = ""
    PAYPAL_CLIENT_ID: str = ""
    PAYPAL_CLIENT_SECRET: str = ""
    
    # Platform Settings
    PLATFORM_NAME: str = "AffiliateMLM Platform"
    PLATFORM_URL: str = "http://localhost:8000"
    COMMISSION_PLATFORM_FEE: float = 0.05  # 5% platform fee
    MINIMUM_PAYOUT_THRESHOLD: float = 50.00
    PAYOUT_FREQUENCY: str = "weekly"  # weekly or monthly
    
    # MLM Configuration
    MLM_MAX_DEPTH: int = 5
    MLM_OVERRIDE_PERCENTAGES: List[float] = [5.0, 4.0, 3.0, 2.0, 1.0]  # Levels 1-5
    
    # First user will be super admin
    FIRST_SUPERUSER_EMAIL: str = "admin@affiliateplatform.com"
    FIRST_SUPERUSER_PASSWORD: str = "admin123"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()