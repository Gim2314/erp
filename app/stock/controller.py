from bson import ObjectId
from decimal import Decimal
from datetime import datetime

from renus.core.request import Request
from renus.core.response import JsonResponse
from renus.core.validation.validate import Validate, vr

from app.stock.model import (
    Items, Item,
    Warehouses, Warehouse,
    StockEntries, StockEntry,
    StockEntryItems, StockEntryItem,
    StockLedgerEntries, StockLedgerEntry,
    Batches, Batch,
    SerialNos, SerialNo,
    ItemGroups, ItemGroup,
    OpeningStockBalances, OpeningStockBalance,
    FiscalYearClosures, FiscalYearClosure
)
from app.extension.codenus.table.model import Table
from app.stock.service import StockService


class ItemController:
    """کنترلر مدیریت کالاها"""
    
    def __init__(self, request: Request) -> None:
        self.request = request

    def __inputs(self, id=None):
        return Validate(self.request.inputs).rules(
            {
                "item_code": [vr.Required, vr.String, vr.MaxLen(50), vr.Unique(Items(self.request), "item_code", id)],
                "item_name": [vr.Required, vr.String, vr.MaxLen(200)],
                "item_name_en": [vr.String, vr.MaxLen(200)],
                "item_group": [vr.Required, vr.ObjectId],
                "brand": [vr.ObjectId],
                "is_stock_item": [vr.Bool],
                "is_service_item": [vr.Bool],
                "is_asset_item": [vr.Bool],
                "stock_uom": [vr.Required, vr.String, vr.MaxLen(20)],
                "purchase_uom": [vr.String, vr.MaxLen(20)],
                "sales_uom": [vr.String, vr.MaxLen(20)],
                "standard_rate": [vr.Decimal],
                "valuation_rate": [vr.Decimal],
                "last_purchase_rate": [vr.Decimal],
                "last_sales_rate": [vr.Decimal],
                "maintain_stock": [vr.Bool],
                "min_order_qty": [vr.Decimal],
                "reorder_level": [vr.Decimal],
                "valuation_method": [vr.String, vr.InList(["Moving Average", "FIFO", "LIFO"])],
                "has_serial_no": [vr.Bool],
                "has_batch_no": [vr.Bool],
                "is_active": [vr.Bool],
                "is_purchase_item": [vr.Bool],
                "is_sales_item": [vr.Bool],
                "is_pro_item": [vr.Bool],
                "default_warehouse": [vr.ObjectId],
                "income_account": [vr.ObjectId],
                "expense_account": [vr.ObjectId],
                "asset_account": [vr.ObjectId],
                "company": [vr.Required, vr.ObjectId],
                "description": [vr.String, vr.MaxLen(1000)],
                "item_image": [vr.String]
            }
        )

    def index(self):
        """دریافت لیست کالاها"""
        m = Table(Items(self.request))
        m.fields = {
            "_id": {"type": "r-text-input", "formInput": False},
            "item_code": {"type": "r-text-input", "props": {"rules": ["required"]}},
            "item_name": {"type": "r-text-input", "props": {"rules": ["required"]}},
            "item_group": {"type": "r-select"},
            "stock_uom": {"type": "r-text-input"},
            "standard_rate": {"type": "r-number-input"},
            "is_active": {"type": "r-switch"},
            "updated_at": {"type": "r-time-ago", "formInput": False},
        }
        m.search_fields = ["item_code", "item_name", "item_group"]
        return JsonResponse(m.index())

    def store(self):
        """ایجاد کالای جدید"""
        data = self.__inputs()
        Items(self.request).create(data)
        return JsonResponse({"msg": "stored"})

    def update(self, id):
        """بروزرسانی کالا"""
        data = self.__inputs(id)
        Items(self.request).where({"_id": id}).update(data)
        return JsonResponse({"msg": "updated"})

    def delete(self, id):
        """حذف کالا"""
        Items(self.request).where({"_id": id}).delete()
        return JsonResponse({"msg": "deleted"})

    def show(self, id):
        """دریافت جزئیات کالا"""
        item = Items(self.request).where({"_id": id}).first()
        if not item:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        return JsonResponse(item)

    def get_stock(self, id):
        """دریافت موجودی فعلی کالا"""
        item = Items(self.request).where({"_id": ObjectId(id)}).first()
        if not item:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        
        stock = Items(self.request).get_current_stock(ObjectId(id))
        return JsonResponse({"item_id": id, "current_stock": str(stock)})


class WarehouseController:
    """کنترلر مدیریت انبارها"""
    
    def __init__(self, request: Request) -> None:
        self.request = request

    def __inputs(self, id=None):
        return Validate(self.request.inputs).rules(
            {
                "warehouse_code": [vr.Required, vr.String, vr.MaxLen(50), vr.Unique(Warehouses(self.request), "warehouse_code", id)],
                "warehouse_name": [vr.Required, vr.String, vr.MaxLen(200)],
                "warehouse_name_en": [vr.String, vr.MaxLen(200)],
                "parent_warehouse": [vr.ObjectId],
                "level": [vr.Integer, vr.Min(1), vr.Max(10)],
                "is_group": [vr.Bool],
                "warehouse_type": [vr.String, vr.MaxLen(50)],
                "address_line_1": [vr.String, vr.MaxLen(200)],
                "address_line_2": [vr.String, vr.MaxLen(200)],
                "city": [vr.String, vr.MaxLen(100)],
                "state": [vr.String, vr.MaxLen(100)],
                "postal_code": [vr.String, vr.MaxLen(20)],
                "country": [vr.String, vr.MaxLen(100)],
                "is_active": [vr.Bool],
                "company": [vr.Required, vr.ObjectId],
                "account": [vr.ObjectId],
                "cost_center": [vr.ObjectId],
                "manager": [vr.String],
                "description": [vr.String, vr.MaxLen(500)]
            }
        )

    def index(self):
        """دریافت لیست انبارها"""
        m = Table(Warehouses(self.request))
        m.fields = {
            "_id": {"type": "r-text-input", "formInput": False},
            "warehouse_code": {"type": "r-text-input", "props": {"rules": ["required"]}},
            "warehouse_name": {"type": "r-text-input", "props": {"rules": ["required"]}},
            "warehouse_type": {"type": "r-text-input"},
            "is_active": {"type": "r-switch"},
            "updated_at": {"type": "r-time-ago", "formInput": False},
        }
        m.search_fields = ["warehouse_code", "warehouse_name", "warehouse_type"]
        return JsonResponse(m.index())

    def store(self):
        """ایجاد انبار جدید"""
        data = self.__inputs()
        Warehouses(self.request).create(data)
        return JsonResponse({"msg": "stored"})

    def update(self, id):
        """بروزرسانی انبار"""
        data = self.__inputs(id)
        Warehouses(self.request).where({"_id": id}).update(data)
        return JsonResponse({"msg": "updated"})

    def delete(self, id):
        """حذف انبار"""
        Warehouses(self.request).where({"_id": id}).delete()
        return JsonResponse({"msg": "deleted"})

    def show(self, id):
        """دریافت جزئیات انبار"""
        warehouse = Warehouses(self.request).where({"_id": id}).first()
        if not warehouse:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        return JsonResponse(warehouse)


class StockEntryController:
    """کنترلر مدیریت حواله‌های انبار"""
    
    def __init__(self, request: Request) -> None:
        self.request = request

    def __inputs(self, id=None):
        return Validate(self.request.inputs).rules(
            {
                "voucher_no": [vr.Required, vr.String, vr.MaxLen(50)],
                "voucher_type": [vr.Required, vr.String, vr.MaxLen(50)],
                "purpose": [vr.Required, vr.String, vr.MaxLen(100)],
                "posting_date": [vr.Required, vr.Date],
                "transaction_date": [vr.Date],
                "status": [vr.String, vr.InList(["Draft", "Submitted", "Cancelled"])],
                "is_return": [vr.Bool],
                "return_against": [vr.ObjectId],
                "company": [vr.Required, vr.ObjectId],
                "from_warehouse": [vr.ObjectId],
                "to_warehouse": [vr.ObjectId],
                "user_remark": [vr.String, vr.MaxLen(500)],
                "narration": [vr.String, vr.MaxLen(1000)],
                "items": [vr.Required, vr.List],
            }
        )

    def index(self):
        """دریافت لیست حواله‌های انبار"""
        m = Table(StockEntries(self.request))
        m.fields = {
            "_id": {"type": "r-text-input", "formInput": False},
            "voucher_no": {"type": "r-text-input", "props": {"rules": ["required"]}},
            "voucher_type": {"type": "r-text-input"},
            "purpose": {"type": "r-text-input"},
            "posting_date": {"type": "r-date-input"},
            "status": {"type": "r-select", "props": {"options": ["Draft", "Submitted", "Cancelled"]}},
            "total_qty": {"type": "r-number-input", "formInput": False},
            "total_amount": {"type": "r-number-input", "formInput": False},
            "updated_at": {"type": "r-time-ago", "formInput": False},
        }
        m.search_fields = ["voucher_no", "voucher_type", "purpose"]
        return JsonResponse(m.index())

    def store(self):
        """ایجاد حواله انبار جدید"""
        data = self.__inputs()
        
        # محاسبه مجموع
        items = data.get('items', [])
        total_qty = sum(Decimal(str(item.get('qty', 0))) for item in items)
        total_amount = sum(Decimal(str(item.get('amount', 0))) for item in items)
        
        data['total_qty'] = total_qty
        data['total_amount'] = total_amount
        
        # ایجاد سند اصلی
        entry_id = StockEntries(self.request).create(data)
        
        # ایجاد سطوح
        for item in items:
            item['stock_entry'] = entry_id
            item['company'] = data['company']
            StockEntryItems(self.request).create(item)
        
        return JsonResponse({"msg": "stored", "entry_id": str(entry_id)})

    def update(self, id):
        """بروزرسانی حواله انبار"""
        data = self.__inputs(id)
        
        entry = StockEntries(self.request).where({"_id": ObjectId(id)}).first()
        if entry and entry.get('status') != 'Draft':
            return JsonResponse({"msg": "cannot_update_submitted_entry", "success": False}, 400)
        
        StockEntries(self.request).where({"_id": ObjectId(id)}).update(data)
        return JsonResponse({"msg": "updated"})

    def delete(self, id):
        """حذف حواله انبار"""
        entry = StockEntries(self.request).where({"_id": ObjectId(id)}).first()
        if entry and entry.get('status') != 'Draft':
            return JsonResponse({"msg": "cannot_delete_submitted_entry", "success": False}, 400)
        
        StockEntryItems(self.request).where({"stock_entry": ObjectId(id)}).delete()
        StockEntries(self.request).where({"_id": ObjectId(id)}).delete()
        return JsonResponse({"msg": "deleted"})

    def show(self, id):
        """دریافت جزئیات حواله با سطوح"""
        entry = StockEntries(self.request).where({"_id": ObjectId(id)}).first()
        if not entry:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        
        items = StockEntryItems(self.request).where({"stock_entry": ObjectId(id)}).get()
        entry['items'] = items
        
        return JsonResponse(entry)

    def submit(self, id):
        """ثبت نهایی حواله انبار"""
        entry = StockEntries(self.request).where({"_id": ObjectId(id)}).first()
        if not entry:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        
        if entry.get('status') != 'Draft':
            return JsonResponse({"msg": "only_draft_can_be_submitted", "success": False}, 400)
        
        # بروزرسانی وضعیت
        StockEntries(self.request).where({"_id": ObjectId(id)}).update({
            "status": "Submitted",
            "approved_by": self.request.user.get('_id') if hasattr(self.request, 'user') else None,
            "approved_at": datetime.now()
        })
        
        # ثبت در دفتر کل انبار و بروزرسانی موجودی
        self._post_stock_ledger(ObjectId(id))
        
        return JsonResponse({"msg": "submitted"})

    def _post_stock_ledger(self, entry_id):
        """ثبت حرکات در دفتر کل انبار"""
        entry = StockEntries(self.request).where({"_id": entry_id}).first()
        items = StockEntryItems(self.request).where({"stock_entry": entry_id}).get()
        
        for item in items:
            qty = Decimal(str(item.get('qty', 0)))
            rate = Decimal(str(item.get('basic_rate', 0)))
            
            # برای خروج از انبار
            if item.get('s_warehouse'):
                StockLedgerEntries(self.request).create({
                    "posting_date": entry.get('posting_date'),
                    "posting_time": datetime.now(),
                    "creation": datetime.now(),
                    "item": item.get('item'),
                    "warehouse": item.get('s_warehouse'),
                    "actual_qty": -qty,
                    "incoming_qty": Decimal('0.00'),
                    "outgoing_qty": qty,
                    "rate": rate,
                    "balance_value": -qty * rate,
                    "valuation_rate": rate,
                    "voucher_type": entry.get('voucher_type'),
                    "voucher_no": entry.get('voucher_no'),
                    "company": entry.get('company'),
                    "remarks": entry.get('narration')
                })
            
            # برای ورود به انبار
            if item.get('t_warehouse'):
                StockLedgerEntries(self.request).create({
                    "posting_date": entry.get('posting_date'),
                    "posting_time": datetime.now(),
                    "creation": datetime.now(),
                    "item": item.get('item'),
                    "warehouse": item.get('t_warehouse'),
                    "actual_qty": qty,
                    "incoming_qty": qty,
                    "outgoing_qty": Decimal('0.00'),
                    "rate": rate,
                    "balance_value": qty * rate,
                    "valuation_rate": rate,
                    "voucher_type": entry.get('voucher_type'),
                    "voucher_no": entry.get('voucher_no'),
                    "company": entry.get('company'),
                    "remarks": entry.get('narration')
                })


class StockLedgerController:
    """کنترلر گزارش‌گیری دفتر کل انبار"""
    
    def __init__(self, request: Request) -> None:
        self.request = request

    def get_balance(self, item_id, warehouse_id, until_date=None):
        """دریافت مانده موجودی"""
        balance = StockLedgerEntries(self.request).get_stock_balance(
            ObjectId(item_id),
            ObjectId(warehouse_id),
            datetime.fromisoformat(until_date) if until_date else None
        )
        return JsonResponse({"item_id": item_id, "warehouse_id": warehouse_id, "balance": str(balance)})

    def get_ledger(self, item_id=None, warehouse_id=None, from_date=None, to_date=None):
        """دریافت گزارش دفتر کل"""
        query = {}
        
        if item_id:
            query["item"] = ObjectId(item_id)
        if warehouse_id:
            query["warehouse"] = ObjectId(warehouse_id)
        if from_date and to_date:
            query["posting_date"] = {"$gte": datetime.fromisoformat(from_date), "$lte": datetime.fromisoformat(to_date)}
        
        entries = StockLedgerEntries(self.request).where(query).get()
        return JsonResponse(entries)


class OpeningStockController:
    """کنترلر مدیریت موجودی اول دوره"""
    
    def __init__(self, request: Request) -> None:
        self.request = request
        self.stock_service = StockService(request)

    def __inputs(self, id=None):
        return Validate(self.request.inputs).rules(
            {
                "voucher_no": [vr.String, vr.MaxLen(50)],
                "posting_date": [vr.Required, vr.Date],
                "fiscal_year": [vr.Required, vr.ObjectId],
                "company": [vr.Required, vr.ObjectId],
                "user_remark": [vr.String, vr.MaxLen(500)],
                "narration": [vr.String, vr.MaxLen(1000)],
                "items": [vr.Required, vr.List]
            }
        )

    def index(self):
        """دریافت لیست اسناد موجودی اول دوره"""
        m = Table(OpeningStockBalances(self.request))
        m.fields = {
            "_id": {"type": "r-text-input", "formInput": False},
            "voucher_no": {"type": "r-text-input", "props": {"rules": ["required"]}},
            "posting_date": {"type": "r-date-input"},
            "fiscal_year": {"type": "r-select"},
            "total_qty": {"type": "r-number-input", "formInput": False},
            "total_amount": {"type": "r-number-input", "formInput": False},
            "status": {"type": "r-select", "props": {"options": ["Draft", "Submitted", "Cancelled"]}},
            "updated_at": {"type": "r-time-ago", "formInput": False},
        }
        m.search_fields = ["voucher_no", "posting_date"]
        return JsonResponse(m.index())

    def store(self):
        """ایجاد سند موجودی اول دوره جدید"""
        data = self.__inputs()
        
        items = data.get('items', [])
        
        entry_id = self.stock_service.create_opening_stock_balance(
            company_id=data['company'],
            fiscal_year_id=data['fiscal_year'],
            posting_date=data['posting_date'],
            items=items,
            user_remark=data.get('user_remark', '')
        )
        
        return JsonResponse({"msg": "stored", "entry_id": str(entry_id)})

    def show(self, id):
        """دریافت جزئیات سند موجودی اول دوره"""
        opening = OpeningStockBalances(self.request).where({"_id": ObjectId(id)}).first()
        if not opening:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        
        return JsonResponse(opening)


class FiscalYearClosureController:
    """کنترلر مدیریت بستن سال مالی"""
    
    def __init__(self, request: Request) -> None:
        self.request = request
        self.stock_service = StockService(request)

    def __inputs(self, id=None):
        return Validate(self.request.inputs).rules(
            {
                "fiscal_year": [vr.Required, vr.ObjectId],
                "new_fiscal_year": [vr.Required, vr.ObjectId],
                "company": [vr.Required, vr.ObjectId],
                "closing_date": [vr.Required, vr.Date],
                "close_type": [vr.String, vr.InList(["Full", "Partial"])],
                "user_remark": [vr.String, vr.MaxLen(500)]
            }
        )

    def index(self):
        """دریافت لیست عملیات بستن سال مالی"""
        m = Table(FiscalYearClosures(self.request))
        m.fields = {
            "_id": {"type": "r-text-input", "formInput": False},
            "closure_no": {"type": "r-text-input"},
            "fiscal_year": {"type": "r-select"},
            "new_fiscal_year": {"type": "r-select"},
            "closing_date": {"type": "r-date-input"},
            "status": {"type": "r-select", "props": {"options": ["Draft", "In Progress", "Completed", "Failed"]}},
            "net_profit_loss": {"type": "r-number-input", "formInput": False},
            "total_stock_value": {"type": "r-number-input", "formInput": False},
            "completed_at": {"type": "r-time-ago", "formInput": False},
        }
        m.search_fields = ["closure_no", "fiscal_year"]
        return JsonResponse(m.index())

    def store(self):
        """اجرای عملیات بستن سال مالی"""
        data = self.__inputs()
        
        closure_id = self.stock_service.close_fiscal_year(
            company_id=data['company'],
            fiscal_year_id=data['fiscal_year'],
            new_fiscal_year_id=data['new_fiscal_year'],
            closing_date=data['closing_date'],
            close_type=data.get('close_type', 'Full'),
            user_remark=data.get('user_remark', '')
        )
        
        closure = FiscalYearClosures(self.request).where({"_id": closure_id}).first()
        return JsonResponse({"msg": "completed", "closure": closure})

    def show(self, id):
        """دریافت جزئیات عملیات بستن سال مالی"""
        closure = FiscalYearClosures(self.request).where({"_id": ObjectId(id)}).first()
        if not closure:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        
        return JsonResponse(closure)
