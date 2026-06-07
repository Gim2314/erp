from datetime import datetime
from typing import List, Optional
from decimal import Decimal

from bson import ObjectId
from renus.core.model import ModelBase, ReModel

from app.extension.codenus.activity.service import ActivityService


class ItemGroup(ReModel):
    """گروه کالایی - برای دسته‌بندی کالاها"""
    
    _id: ObjectId
    
    group_code: str
    group_name: str
    group_name_en: Optional[str] = None
    parent_group: Optional[ObjectId] = None
    level: int = 1
    is_group: bool = False
    
    company: ObjectId
    
    is_active: bool = True
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class ItemGroups(ModelBase[ItemGroup]):
    collection_name = "item_groups"
    document_model = ItemGroup
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)


class Item(ReModel):
    """
    مدل کالا/قلم (Item)
    تعریف کالاها و خدمات در سیستم
    """
    
    _id: ObjectId
    
    # اطلاعات پایه
    item_code: str  # کد کالا (منحصر به فرد)
    item_name: str  # نام کالا
    item_name_en: Optional[str] = None
    
    # گروه و دسته‌بندی
    item_group: ObjectId  # مرجع به گروه کالایی
    brand: Optional[ObjectId] = None  # برند
    
    # نوع کالا
    is_stock_item: bool = True  # آیا کالای فیزیکی است؟
    is_service_item: bool = False  # آیا خدمت است؟
    is_asset_item: bool = False  # آیا دارایی ثابت است؟
    
    # واحد اندازه‌گیری
    stock_uom: str  # واحد اندازه‌گیری اصلی (مثلاً عدد، کیلوگرم، متر)
    purchase_uom: Optional[str] = None  # واحد خرید
    sales_uom: Optional[str] = None  # واحد فروش
    
    # قیمت‌گذاری
    standard_rate: Decimal = Decimal('0.00')  # نرخ استاندارد
    valuation_rate: Decimal = Decimal('0.00')  # نرخ ارزش‌گذاری (میانگین موزون)
    last_purchase_rate: Decimal = Decimal('0.00')  # آخرین نرخ خرید
    last_sales_rate: Decimal = Decimal('0.00')  # آخرین نرخ فروش
    
    # کنترل موجودی
    maintain_stock: bool = True  # آیا موجودی نگهداری شود؟
    min_order_qty: Decimal = Decimal('0.00')  # حداقل مقدار سفارش
    reorder_level: Decimal = Decimal('0.00')  # سطح سفارش مجدد
    
    # روش ارزش‌گذاری
    valuation_method: str = "Moving Average"  # Moving Average, FIFO, LIFO
    
    # شماره سریال و بچ
    has_serial_no: bool = False  # آیا شماره سریال دارد؟
    has_batch_no: bool = False  # آیا شماره بچ دارد؟
    
    # وضعیت
    is_active: bool = True
    is_purchase_item: bool = True  # آیا قابل خرید است؟
    is_sales_item: bool = True  # آیا قابل فروش است？
    is_pro_item: bool = False  # آیا در تولید استفاده می‌شود؟
    
    # حساب‌های حسابداری مرتبط
    default_warehouse: Optional[ObjectId] = None  # انبار پیش‌فرض
    income_account: Optional[ObjectId] = None  # حساب درآمد
    expense_account: Optional[ObjectId] = None  # حساب هزینه
    asset_account: Optional[ObjectId] = None  # حساب دارایی
    
    # شرکت
    company: ObjectId
    
    # توضیحات
    description: Optional[str] = None
    item_image: Optional[str] = None
    
    # اطلاعات تاریخی
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class Items(ModelBase[Item]):
    collection_name = "items"
    document_model = Item
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)
    
    def get_current_stock(self, item_id: ObjectId, warehouse_id: ObjectId = None) -> Decimal:
        """دریافت موجودی فعلی یک کالا"""
        query = {"item": item_id}
        if warehouse_id:
            query["warehouse"] = warehouse_id
        
        ledger_entries = StockLedgerEntries(self.request).where(query).get()
        total_qty = Decimal('0.00')
        
        for entry in ledger_entries:
            if entry.get('actual_qty'):
                total_qty += Decimal(str(entry['actual_qty']))
        
        return total_qty


class Warehouse(ReModel):
    """
    مدل انبار (Warehouse)
    تعریف مکان‌های ذخیره‌سازی کالا
    """
    
    _id: ObjectId
    
    warehouse_code: str
    warehouse_name: str
    warehouse_name_en: Optional[str] = None
    
    # ساختار درختی
    parent_warehouse: Optional[ObjectId] = None
    level: int = 1
    is_group: bool = False
    
    # نوع انبار
    warehouse_type: str = "Store"  # Store, Godown, Shop Floor, etc.
    
    # آدرس
    address_line_1: Optional[str] = None
    address_line_2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None
    
    # وضعیت
    is_active: bool = True
    
    # شرکت
    company: ObjectId
    
    # حساب‌های حسابداری
    account: Optional[ObjectId] = None  # حساب انبار در حسابداری
    cost_center: Optional[ObjectId] = None
    
    # مدیر انبار
    manager: Optional[str] = None
    
    # توضیحات
    description: Optional[str] = None
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class Warehouses(ModelBase[Warehouse]):
    collection_name = "warehouses"
    document_model = Warehouse
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)


class Batch(ReModel):
    """
    مدل بچ/سری ساخت (Batch)
    برای ردیابی گروه‌های تولید یا خرید کالا
    """
    
    _id: ObjectId
    
    batch_no: str  # شماره بچ (منحصر به فرد)
    item: ObjectId  # کالای مرتبط
    
    # تاریخ‌ها
    manufacturing_date: Optional[datetime] = None  # تاریخ تولید
    expiry_date: Optional[datetime] = None  # تاریخ انقضا
    
    # وضعیت
    is_active: bool = True
    
    # شرکت
    company: ObjectId
    
    # توضیحات
    description: Optional[str] = None
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class Batches(ModelBase[Batch]):
    collection_name = "batches"
    document_model = Batch
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)


class SerialNo(ReModel):
    """
    مدل شماره سریال (Serial Number)
    برای ردیابی تکی کالاها
    """
    
    _id: ObjectId
    
    serial_no: str  # شماره سریال (منحصر به فرد)
    item: ObjectId  # کالای مرتبط
    
    # وضعیت
    status: str = "Available"  # Available, Delivered, Expired, Damaged
    
    # مالکیت
    warehouse: Optional[ObjectId] = None  # انبار فعلی
    customer: Optional[ObjectId] = None  # مشتری (اگر تحویل داده شده)
    
    # تاریخ‌ها
    delivery_date: Optional[datetime] = None
    warranty_expiry_date: Optional[datetime] = None
    
    # شرکت
    company: ObjectId
    
    # توضیحات
    description: Optional[str] = None
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class SerialNos(ModelBase[SerialNo]):
    collection_name = "serial_nos"
    document_model = SerialNo
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)


class StockEntryItem(ReModel):
    """
    سطر حواله انبار
    """
    
    _id: ObjectId
    
    stock_entry: ObjectId  # مرجع به حواله اصلی
    
    item: ObjectId  # کالا
    item_name: Optional[str] = None
    item_code: Optional[str] = None
    
    # مقادیر
    qty: Decimal = Decimal('0.00')  # مقدار
    transfer_qty: Decimal = Decimal('0.00')  # مقدار انتقالی
    basic_rate: Decimal = Decimal('0.00')  # نرخ پایه
    amount: Decimal = Decimal('0.00')  # مبلغ کل
    
    # انبارها
    s_warehouse: Optional[ObjectId] = None  # انبار مبدأ (برای خروج)
    t_warehouse: Optional[ObjectId] = None  # انبار مقصد (برای ورود)
    
    # بچ و سریال
    batch_no: Optional[ObjectId] = None
    serial_nos: List[str] = []
    
    # مرکز هزینه
    cost_center: Optional[ObjectId] = None
    
    # توضیحات
    description: Optional[str] = None
    
    company: ObjectId
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class StockEntryItems(ModelBase[StockEntryItem]):
    collection_name = "stock_entry_items"
    document_model = StockEntryItem
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)
    
    def get_items_by_entry(self, entry_id: ObjectId) -> list:
        return self.where({"stock_entry": entry_id}).get()


class StockEntry(ReModel):
    """
    مدل حواله انبار (Stock Entry)
    سند حرکت کالا بین انبارها یا ورود/خروج از انبار
    """
    
    _id: ObjectId
    
    # شماره و نوع
    voucher_no: str  # شماره سند
    voucher_type: str  # Material Issue, Material Receipt, Material Transfer, Repack, etc.
    purpose: str  # هدف حواله
    
    # تاریخ
    posting_date: datetime
    transaction_date: Optional[datetime] = None
    
    # وضعیت
    status: str = "Draft"  # Draft, Submitted, Cancelled
    is_return: bool = False  # آیا برگشتی است؟
    return_against: Optional[ObjectId] = None
    
    # شرکت و انبارها
    company: ObjectId
    from_warehouse: Optional[ObjectId] = None
    to_warehouse: Optional[ObjectId] = None
    
    # توضیحات
    user_remark: Optional[str] = None
    narration: Optional[str] = None
    
    # سطوح
    items: List[StockEntryItem] = []
    
    # ارزش کل
    total_amount: Decimal = Decimal('0.00')
    total_qty: Decimal = Decimal('0.00')
    
    # تاییدیه
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    
    # اسناد حسابداری مرتبط
    journal_entry: Optional[ObjectId] = None
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class StockEntries(ModelBase[StockEntry]):
    collection_name = "stock_entries"
    document_model = StockEntry
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)
    
    def get_pending_entries(self, company_id: ObjectId) -> list:
        return self.where({"company": company_id, "status": "Draft"}).get()


class StockLedgerEntry(ReModel):
    """
    مدل دفتر کل انبار (Stock Ledger Entry)
    ثبت تمام حرکات موجودی برای گزارش‌گیری و ردیابی
    """
    
    _id: ObjectId
    
    # تاریخ و زمان
    posting_date: datetime
    posting_time: datetime
    creation: datetime
    
    # کالا و انبار
    item: ObjectId
    warehouse: ObjectId
    item_code: Optional[str] = None
    warehouse_name: Optional[str] = None
    
    # مقادیر
    actual_qty: Decimal = Decimal('0.00')  # مقدار واقعی (مثبت برای ورود، منفی برای خروج)
    incoming_qty: Decimal = Decimal('0.00')  # مقدار ورودی
    outgoing_qty: Decimal = Decimal('0.00')  # مقدار خروجی
    
    # قیمت
    rate: Decimal = Decimal('0.00')  # نرخ واحد
    balance_value: Decimal = Decimal('0.00')  # ارزش مانده
    valuation_rate: Decimal = Decimal('0.00')  # نرخ ارزش‌گذاری
    
    # بچ و سریال
    batch_no: Optional[ObjectId] = None
    serial_no: Optional[str] = None
    
    # سند مرجع
    voucher_type: str  # نوع سند مرجع
    voucher_no: str  # شماره سند مرجع
    voucher_detail_no: Optional[str] = None
    
    # شرکت
    company: ObjectId
    
    # پروژه و مرکز هزینه
    project: Optional[ObjectId] = None
    cost_center: Optional[ObjectId] = None
    
    # توضیحات
    remarks: Optional[str] = None
    
    # مانده پس از این تراکنش
    stock_balance: Decimal = Decimal('0.00')
    stock_value: Decimal = Decimal('0.00')
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class StockLedgerEntries(ModelBase[StockLedgerEntry]):
    collection_name = "stock_ledger_entries"
    document_model = StockLedgerEntry
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)
    
    def get_stock_balance(self, item_id: ObjectId, warehouse_id: ObjectId, until_date: datetime = None) -> Decimal:
        """محاسبه مانده موجودی تا یک تاریخ مشخص"""
        query = {"item": item_id, "warehouse": warehouse_id}
        if until_date:
            query["posting_date"] = {"$lte": until_date}
        
        entries = self.where(query).get()
        balance = Decimal('0.00')
        
        for entry in entries:
            balance += Decimal(str(entry.get('actual_qty', 0)))
        
        return balance


class OpeningStockBalance(ReModel):
    """
    مدل موجودی اول دوره (Opening Stock Balance)
    ثبت موجودی اولیه کالاها در انبارها برای شروع سال مالی یا راه‌اندازی سیستم
    """
    
    _id: ObjectId
    
    # شماره سند
    voucher_no: str  # شماره سند موجودی اول دوره
    
    # تاریخ
    posting_date: datetime  # تاریخ ثبت موجودی اول دوره
    
    # سال مالی مرتبط
    fiscal_year: ObjectId  # مرجع به سال مالی
    
    # وضعیت
    status: str = "Draft"  # Draft, Submitted, Cancelled
    
    # شرکت
    company: ObjectId
    
    # انبار
    warehouse: Optional[ObjectId] = None  # انبار پیش‌فرض (اختیاری - می‌تواند در سطوح مشخص شود)
    
    # توضیحات
    user_remark: Optional[str] = None
    narration: Optional[str] = None
    
    # سطوح موجودی اول دوره
    items: List[dict] = []  # [{item, warehouse, qty, rate, amount, batch_no, ...}, ...]
    
    # ارزش کل
    total_qty: Decimal = Decimal('0.00')
    total_amount: Decimal = Decimal('0.00')
    
    # سند حسابداری ایجاد شده
    journal_entry: Optional[ObjectId] = None
    
    # تاییدیه
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class OpeningStockBalances(ModelBase[OpeningStockBalance]):
    collection_name = "opening_stock_balances"
    document_model = OpeningStockBalance
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)
    
    def get_opening_by_fiscal_year(self, fiscal_year_id: ObjectId) -> list:
        """دریافت تمام اسناد موجودی اول دوره برای یک سال مالی"""
        return self.where({"fiscal_year": fiscal_year_id}).get()
    
    def has_opening_for_item(self, item_id: ObjectId, fiscal_year_id: ObjectId) -> bool:
        """بررسی اینکه آیا برای کالایی در سال مالی مشخص موجودی اول دوره ثبت شده است"""
        result = self.where({
            "fiscal_year": fiscal_year_id,
            "status": "Submitted",
            "items.item": item_id
        }).first()
        return result is not None


class OpeningStockItem(ReModel):
    """
    سطر موجودی اول دوره
    """
    
    _id: ObjectId
    
    opening_stock: ObjectId  # مرجع به سند موجودی اول دوره
    
    # کالا
    item: ObjectId
    item_code: Optional[str] = None
    item_name: Optional[str] = None
    
    # انبار
    warehouse: ObjectId
    
    # مقادیر
    qty: Decimal = Decimal('0.00')  # مقدار
    rate: Decimal = Decimal('0.00')  # نرخ واحد
    amount: Decimal = Decimal('0.00')  # مبلغ کل (qty * rate)
    
    # بچ و سریال
    batch_no: Optional[ObjectId] = None
    serial_nos: List[str] = []
    
    # واحد اندازه‌گیری
    uom: Optional[str] = None
    
    # حساب‌های حسابداری
    valuation_account: Optional[ObjectId] = None  # حساب ارزش‌گذاری موجودی
    
    # توضیحات
    description: Optional[str] = None
    
    company: ObjectId
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class OpeningStockItems(ModelBase[OpeningStockItem]):
    collection_name = "opening_stock_items"
    document_model = OpeningStockItem
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)
    
    def get_items_by_opening(self, opening_id: ObjectId) -> list:
        return self.where({"opening_stock": opening_id}).get()


class FiscalYearClosure(ReModel):
    """
    مدل بستن سال مالی (Fiscal Year Closure)
    ثبت عملیات بستن سال مالی و انتقال مانده‌ها به سال جدید
    """
    
    _id: ObjectId
    
    # شماره سند بستن سال
    closure_no: str
    
    # سال مالی در حال بسته شدن
    fiscal_year: ObjectId  # سالی که بسته می‌شود
    fiscal_year_name: Optional[str] = None
    
    # سال مالی جدید (برای انتقال مانده‌ها)
    new_fiscal_year: ObjectId  # سالی که مانده‌ها به آن منتقل می‌شوند
    new_fiscal_year_name: Optional[str] = None
    
    # شرکت
    company: ObjectId
    
    # تاریخ بستن
    closing_date: datetime  # تاریخ آخرین روز سال مالی
    posting_date: datetime  # تاریخ ثبت عملیات بستن
    
    # وضعیت
    status: str = "Draft"  # Draft, In Progress, Completed, Cancelled
    
    # نوع بستن
    close_type: str = "Full"  # Full (کامل), Partial (جزئی - فقط حساب‌های موقت)
    
    # گزینه‌ها
    carry_forward_leeway: bool = True  # آیا مانده حساب‌های دائم منتقل شود؟
    create_closing_entries: bool = True  # آیا اسناد حسابداری بستن ایجاد شود؟
    allow_negative_stock: bool = False  # آیا موجودی منفی مجاز است؟
    
    # خلاصه عملیات
    total_income: Decimal = Decimal('0.00')  # کل درآمد سال
    total_expense: Decimal = Decimal('0.00')  # کل هزینه سال
    net_profit_loss: Decimal = Decimal('0.00')  # سود/زیان خالص
    total_assets: Decimal = Decimal('0.00')  # کل دارایی‌ها
    total_liabilities: Decimal = Decimal('0.00')  # کل بدهی‌ها
    total_equity: Decimal = Decimal('0.00')  # کل سرمایه
    total_stock_value: Decimal = Decimal('0.00')  # کل ارزش موجودی
    
    # اسناد حسابداری ایجاد شده
    closing_journal_entries: List[ObjectId] = []  # لیست اسناد بستن حساب‌های موقت
    opening_journal_entries: List[ObjectId] = []  # لیست اسناد افتتاحیه سال جدید
    stock_adjustment_entries: List[ObjectId] = []  # اسناد تعدیل موجودی
    
    # گزارش خطاها
    errors: List[str] = []
    warnings: List[str] = []
    
    # توضیحات
    user_remark: Optional[str] = None
    narration: Optional[str] = None
    
    # تاییدیه
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    completed_by: Optional[str] = None
    completed_at: Optional[datetime] = None
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class FiscalYearClosures(ModelBase[FiscalYearClosure]):
    collection_name = "fiscal_year_closures"
    document_model = FiscalYearClosure
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)
    
    def get_closure_by_fiscal_year(self, fiscal_year_id: ObjectId) -> dict:
        """دریافت اطلاعات بستن سال مالی"""
        return self.where({"fiscal_year": fiscal_year_id}).first()
    
    def is_fiscal_year_closed(self, fiscal_year_id: ObjectId) -> bool:
        """بررسی اینکه آیا سال مالی بسته شده است"""
        result = self.where({
            "fiscal_year": fiscal_year_id,
            "status": "Completed"
        }).first()
        return result is not None
