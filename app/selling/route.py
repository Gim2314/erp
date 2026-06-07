from renus.core.config import Config
from renus.core.routing import Router

from app.selling.controller import CustomerController, SalesOrderController, SalesInvoiceController
from app.extension.codenus.permission.middleware import PermissionMiddleware
from app.extension.codenus.user.middleware import AuthMiddleware

# Admin routes برای مدیریت ماژول فروش
admin_router = Router(
    subdomain=Config("app").get("admin_subdomain", "admin"),
    prefix="api/admin",
    middlewares=[AuthMiddleware, PermissionMiddleware("admin")],
)

# CRUD endpoints برای Customers (مشتریان)
admin_router.crud(
    "/customers", CustomerController, middlewares=[PermissionMiddleware("customers")]
)

# CRUD endpoints برای Sales Orders (سفارشات فروش)
admin_router.crud(
    "/sales-orders", SalesOrderController, middlewares=[PermissionMiddleware("sales_orders")]
)
admin_router.post(
    "/sales-orders/{id:oid}/submit",
    SalesOrderController,
    func="submit",
    middlewares=[PermissionMiddleware("sales_orders")]
)

# CRUD endpoints برای Sales Invoices (فاکتورهای فروش)
admin_router.crud(
    "/sales-invoices", SalesInvoiceController, middlewares=[PermissionMiddleware("sales_invoices")]
)
admin_router.post(
    "/sales-invoices/{id:oid}/submit",
    SalesInvoiceController,
    func="submit",
    middlewares=[PermissionMiddleware("sales_invoices")]
)
