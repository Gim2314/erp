"""
Buying Module Routes
"""

from renus.core.config import Config
from renus.core.routing import Router

from app.buying.controller import PurchaseOrderController

# Admin routes for buying
admin_router = Router(
    subdomain=Config("app").get("admin_subdomain", "admin"),
    prefix="api/admin",
)

admin_router.crud("/purchase-orders", PurchaseOrderController)
