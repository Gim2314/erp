from renus.core.config import Config
from renus.core.routing import Router

from app.accounts.controller import AccountController, JournalEntryController, CostCenterController
from app.extension.codenus.permission.middleware import PermissionMiddleware
from app.extension.codenus.user.middleware import AuthMiddleware

# Admin routes برای مدیریت ماژول حسابداری
admin_router = Router(
    subdomain=Config("app").get("admin_subdomain", "admin"),
    prefix="api/admin",
    middlewares=[AuthMiddleware, PermissionMiddleware("admin")],
)

# CRUD endpoints برای Accounts (حساب‌ها)
admin_router.crud(
    "/accounts", AccountController, middlewares=[PermissionMiddleware("accounts")]
)

admin_router.get(
    "/accounts/tree/{company_id:oid}",
    AccountController,
    func="get_tree",
    middlewares=[PermissionMiddleware("accounts")],
)

admin_router.get(
    "/accounts/type/{account_type:str}",
    AccountController,
    func="get_by_type",
    middlewares=[PermissionMiddleware("accounts")],
)

# CRUD endpoints برای Journal Entries (اسناد حسابداری)
admin_router.crud(
    "/journal-entries", JournalEntryController, middlewares=[PermissionMiddleware("journal_entries")]
)

admin_router.post(
    "/journal-entries/{id:oid}/cancel",
    JournalEntryController,
    func="cancel",
    middlewares=[PermissionMiddleware("journal_entries")],
)

admin_router.get(
    "/journal-entries/{id:oid}/ledger",
    JournalEntryController,
    func="get_ledger",
    middlewares=[PermissionMiddleware("journal_entries")],
)

admin_router.get(
    "/journal-entries/fiscal-year/{fiscal_year_id:oid}/period/{period:int}",
    JournalEntryController,
    func="get_by_period",
    middlewares=[PermissionMiddleware("journal_entries")],
)

# دریافت دفتر کل حساب
admin_router.get(
    "/accounts/{account_id:oid}/ledger",
    JournalEntryController,
    func="get_ledger",
    middlewares=[PermissionMiddleware("journal_entries")],
)

# CRUD endpoints برای Cost Centers (مراکز هزینه)
admin_router.crud(
    "/cost-centers", CostCenterController, middlewares=[PermissionMiddleware("cost_centers")]
)
