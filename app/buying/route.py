from renus.core.config import Config
from renus.core.routing import Router

from app.buying.controller import SupplierController, PurchaseOrderController, PurchaseInvoiceController
from app.extension.codenus.permission.middleware import PermissionMiddleware
from app.extension.codenus.user.middleware import AuthMiddleware

# Admin routes برای مدیریت ماژول خرید
admin_router = Router(
    subdomain=Config("app").get("admin_subdomain", "admin"),
    prefix="api/admin",
    middlewares=[AuthMiddleware, PermissionMiddleware("admin")],
)

# CRUD endpoints برای Suppliers (تامین‌کنندگان)
admin_router.crud(
    "/suppliers", SupplierController, middlewares=[PermissionMiddleware("suppliers")]
)

# CRUD endpoints برای Purchase Orders (سفارشات خرید)
admin_router.crud(
    "/purchase-orders", PurchaseOrderController, middlewares=[PermissionMiddleware("purchase_orders")]
)
admin_router.post(
    "/purchase-orders/{id:oid}/submit",
    PurchaseOrderController,
    func="submit",
    middlewares=[PermissionMiddleware("purchase_orders")]
)

# CRUD endpoints برای Purchase Invoices (فاکتورهای خرید)
admin_router.crud(
    "/purchase-invoices", PurchaseInvoiceController, middlewares=[PermissionMiddleware("purchase_invoices")]
)
admin_router.post(
    "/purchase-invoices/{id:oid}/submit",
    PurchaseInvoiceController,
    func="submit",
    middlewares=[PermissionMiddleware("purchase_invoices")]
)
