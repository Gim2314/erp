from renus.core.config import Config
from renus.core.routing import Router

from app.stock.controller import (
    ItemController, WarehouseController, 
    StockEntryController, StockLedgerController,
    OpeningStockController, FiscalYearClosureController
)
from app.extension.codenus.permission.middleware import PermissionMiddleware
from app.extension.codenus.user.middleware import AuthMiddleware

admin_router = Router(
    subdomain=Config("app").get("admin_subdomain", "admin"),
    prefix="api/admin",
    middlewares=[AuthMiddleware, PermissionMiddleware("admin")],
)

admin_router.crud("/items", ItemController, middlewares=[PermissionMiddleware("items")])
admin_router.get("/items/{id:oid}/stock", ItemController, func="get_stock", middlewares=[PermissionMiddleware("items")])

admin_router.crud("/warehouses", WarehouseController, middlewares=[PermissionMiddleware("warehouses")])

admin_router.crud("/stock-entries", StockEntryController, middlewares=[PermissionMiddleware("stock_entries")])
admin_router.post("/stock-entries/{id:oid}/submit", StockEntryController, func="submit", middlewares=[PermissionMiddleware("stock_entries")])

admin_router.get("/stock-ledger/balance/{item_id:oid}/{warehouse_id:oid}", StockLedgerController, func="get_balance", middlewares=[PermissionMiddleware("stock_ledger")])
admin_router.get("/stock-ledger/report", StockLedgerController, func="get_ledger", middlewares=[PermissionMiddleware("stock_ledger")])

# مسیرهای موجودی اول دوره
admin_router.crud("/opening-stock", OpeningStockController, middlewares=[PermissionMiddleware("opening_stock")])

# مسیرهای بستن سال مالی
admin_router.crud("/fiscal-year-closure", FiscalYearClosureController, middlewares=[PermissionMiddleware("fiscal_year_closure")])
