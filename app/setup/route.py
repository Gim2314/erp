from renus.core.config import Config
from renus.core.routing import Router

from app.setup.controller import (
    CompanySetupController,
    NumberSeriesController,
    TaxCategoryController,
    PaymentTermController
)
from app.extension.codenus.permission.middleware import PermissionMiddleware
from app.extension.codenus.user.middleware import AuthMiddleware

# Admin routes برای مدیریت تنظیمات سیستم
admin_router = Router(
    subdomain=Config("app").get("admin_subdomain", "admin"),
    prefix="api/admin",
    middlewares=[AuthMiddleware, PermissionMiddleware("admin")],
)

# CRUD endpoints برای Company Setup (تنظیمات شرکت)
admin_router.crud(
    "/company-setups", CompanySetupController, middlewares=[PermissionMiddleware("company_setup")]
)
admin_router.get(
    "/company-setups/company/{company_id:oid}",
    CompanySetupController,
    func="get_by_company",
    middlewares=[PermissionMiddleware("company_setup")]
)

# CRUD endpoints برای Number Series (سریال شماره‌ها)
admin_router.crud(
    "/number-series", NumberSeriesController, middlewares=[PermissionMiddleware("number_series")]
)
admin_router.get(
    "/number-series/next/{series_name:str}/{company_id:oid}",
    NumberSeriesController,
    func="get_next",
    middlewares=[PermissionMiddleware("number_series")]
)

# CRUD endpoints برای Tax Categories (دسته‌بندی‌های مالیاتی)
admin_router.crud(
    "/tax-categories", TaxCategoryController, middlewares=[PermissionMiddleware("tax_categories")]
)

# CRUD endpoints برای Payment Terms (شرایط پرداخت)
admin_router.crud(
    "/payment-terms", PaymentTermController, middlewares=[PermissionMiddleware("payment_terms")]
)
