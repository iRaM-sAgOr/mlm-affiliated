from fastapi import APIRouter

from app.api.api_v1.endpoints import auth, users, products, sales, commissions, mlm, payouts, admin

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(products.router, prefix="/products", tags=["products"])
api_router.include_router(sales.router, prefix="/sales", tags=["sales"])
api_router.include_router(commissions.router, prefix="/commissions", tags=["commissions"])
api_router.include_router(mlm.router, prefix="/mlm", tags=["mlm"])
api_router.include_router(payouts.router, prefix="/payouts", tags=["payouts"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])