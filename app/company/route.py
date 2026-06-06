from renus.core.config import Config
from renus.core.routing import Router

from app.company.controller import CompanyController
from app.extension.codenus.permission.middleware import PermissionMiddleware
from app.extension.codenus.user.middleware import AuthMiddleware

# Admin routes برای مدیریت Companies
admin_router = Router(
    subdomain=Config("app").get("admin_subdomain", "admin"),
    prefix="api/admin",
    middlewares=[AuthMiddleware, PermissionMiddleware("admin")],
)

# CRUD endpoints برای Companies
admin_router.crud(
    "/companies", CompanyController, middlewares=[PermissionMiddleware("companies")]
)

admin_router.get(
    "/companies/active/list",
    CompanyController,
    func="get_active_companies",
    middlewares=[PermissionMiddleware("companies")],
)


admin_router.get(
    "/companies/active/list",
    CompanyController,
    func="get_active_companies",
)

admin_router.get(
    "/companies/{id:oid}",
    CompanyController,
    func="show",
)

admin_router.get(
    "/companies/abbr/{abbr:str}",
    CompanyController,
    func="show_by_abbr"
)
