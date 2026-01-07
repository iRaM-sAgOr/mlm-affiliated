# Import schemas in dependency order
from app.schemas import auth, role, user

# Then import schemas that depend on user
from app.schemas import product, mlm

# Then import schemas that depend on product and user
from app.schemas import sale, commission, payout

# Model rebuild will be done later when these classes are actually used
# product.ProductWithOwner.model_rebuild()
# sale.SaleWithDetails.model_rebuild()
# commission.CommissionWithDetails.model_rebuild()
# payout.PayoutWithDetails.model_rebuild()

__all__ = [
    "auth",
    "user",
    "product",
    "sale",
    "commission",
    "payout",
    "mlm",
    "role",
]
