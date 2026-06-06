"""
Accounts Module Routes
مسیرهای API برای حسابداری
"""

from renus.core.config import Config
from renus.core.routing import Router

from app.account.controller import (
    AccountController,
    CostCenterController,
    GLEntryController,
    JournalEntryController,
)
from app.extension.codenus.permission.middleware import PermissionMiddleware
from app.extension.codenus.user.middleware import AuthMiddleware

# Admin routes برای حسابداری
admin_router = Router(
    subdomain=Config("app").get("admin_subdomain", "admin"),
    prefix="api/admin",
    middlewares=[AuthMiddleware, PermissionMiddleware("admin")],
)

# Account CRUD endpoints
admin_router.crud(
    "/accounts",
    AccountController,
    middlewares=[PermissionMiddleware("accounts")],
)

# Account custom endpoints
admin_router.get(
    "/accounts/tree/get",
    AccountController,
    func="get_account_tree",
    middlewares=[PermissionMiddleware("accounts")],
)

admin_router.get(
    "/accounts/{id:oid}/balance",
    AccountController,
    func="get_account_balance",
    middlewares=[PermissionMiddleware("accounts")],
)

# CostCenter CRUD endpoints
admin_router.crud(
    "/cost-centers",
    CostCenterController,
    middlewares=[PermissionMiddleware("accounts")],
)

# CostCenter custom endpoints
admin_router.get(
    "/cost-centers/tree/get",
    CostCenterController,
    func="get_cost_center_tree",
    middlewares=[PermissionMiddleware("accounts")],
)

# JournalEntry CRUD endpoints
admin_router.crud(
    "/journal-entries",
    JournalEntryController,
    middlewares=[PermissionMiddleware("accounts")],
)

# JournalEntry custom endpoints
admin_router.post(
    "/journal-entries/{id:oid}/submit",
    JournalEntryController,
    func="submit",
    middlewares=[PermissionMiddleware("accounts")],
)

admin_router.post(
    "/journal-entries/{id:oid}/cancel",
    JournalEntryController,
    func="cancel",
    middlewares=[PermissionMiddleware("accounts")],
)

admin_router.get(
    "/journal-entries/range/get",
    JournalEntryController,
    func="get_by_date_range",
    middlewares=[PermissionMiddleware("accounts")],
)

# General Ledger endpoints
admin_router.get(
    "/ledger/account",
    GLEntryController,
    func="get_account_ledger",
    middlewares=[PermissionMiddleware("accounts")],
)

admin_router.get(
    "/ledger/trial-balance",
    GLEntryController,
    func="get_trial_balance",
    middlewares=[PermissionMiddleware("accounts")],
)

admin_router.get(
    "/ledger/balance-sheet",
    GLEntryController,
    func="get_balance_sheet",
    middlewares=[PermissionMiddleware("accounts")],
)

admin_router.get(
    "/ledger/profit-loss",
    GLEntryController,
    func="get_profit_loss",
    middlewares=[PermissionMiddleware("accounts")],
)
