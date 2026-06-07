from datetime import datetime
from typing import List, Optional
from decimal import Decimal

from bson import ObjectId
from renus.core.model import ModelBase, ReModel

from app.extension.codenus.activity.service import ActivityService


class Account(ReModel):
    """
    مدل حساب حسابداری - Chart of Accounts
    ساختار درختی حساب‌ها با پشتیبانی از حساب‌های کل، معین و تفصیلی
    """

    _id: ObjectId

    # اطلاعات پایه حساب
    account_code: str  # کد حساب (منحصر به فرد)
    account_name: str  # نام حساب
    account_name_en: Optional[str] = None  # نام انگلیسی حساب
    
    # نوع حساب و سطح
    account_type: str  # Asset, Liability, Equity, Income, Expense
    account_group: Optional[str] = None  # گروه حساب (برای گزارش‌گیری)
    level: int = 1  # سطح حساب (1=کل, 2=معین, 3=تفصیلی)
    
    # حساب والد برای ساختار درختی
    parent_account: Optional[ObjectId] = None  # مرجع به حساب والد
    
    # وضعیت حساب
    is_active: bool = True  # فعال/غیرفعال
    is_group: bool = False  # آیا این حساب یک گروه است؟
    is_bank_account: bool = False  # آیا حساب بانکی است؟
    is_cash_account: bool = False  # آیا حساب نقدی است؟
    
    # اطلاعات بانکی (اگر حساب بانکی باشد)
    bank_name: Optional[str] = None  # نام بانک
    bank_account_number: Optional[str] = None  # شماره حساب بانکی
    bank_branch: Optional[str] = None  # شعبه بانک
    iban: Optional[str] = None  # شماره شبا
    
    # ارز
    currency: Optional[str] = None  # ارز حساب (اگر چند ارزی باشد)
    
    # تراز
    balance: Decimal = Decimal('0.00')  # مانده فعلی
    debit_balance: Decimal = Decimal('0.00')  # مانده بدهکار
    credit_balance: Decimal = Decimal('0.00')  # مانده بستانکار
    
    # شرکت مرتبط
    company: ObjectId  # مرجع به شرکت
    
    # توضیحات
    description: Optional[str] = None
    
    # اطلاعات تاریخی
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class Accounts(ModelBase[Account]):
    """مدیریت مجموعه حساب‌ها"""

    collection_name = "accounts"
    document_model = Account

    def __init__(self, request) -> None:
        super().__init__()
        self.request = request

    def boot_event(self, typ: str, old, new, session=None):
        """تریگر رویدادهای تغییرات"""
        ActivityService().handle(
            typ, old, new, self.request, self.collection_name, session
        )

    def get_child_accounts(self, parent_id: ObjectId) -> list:
        """دریافت تمام حساب‌های فرزند یک حساب والد"""
        return self.where({"parent_account": parent_id}).get()

    def get_account_tree(self, company_id: ObjectId) -> list:
        """دریافت ساختار درختی حساب‌ها برای یک شرکت"""
        accounts = self.where({"company": company_id, "is_active": True}).get()
        return self._build_tree(accounts)

    def _build_tree(self, accounts: list, parent_id: ObjectId = None) -> list:
        """ساختار درختی را از لیست حساب‌ها می‌سازد"""
        tree = []
        for account in accounts:
            if account.get("parent_account") == parent_id:
                children = self._build_tree(accounts, account["_id"])
                account["children"] = children
                tree.append(account)
        return tree


class JournalEntryLine(ReModel):
    """
    مدل سطر سند حسابداری
    هر سند حسابداری شامل چندین سطر بدهکار و بستانکار است
    """

    _id: ObjectId

    # مرجع به سند اصلی
    journal_entry: ObjectId  # مرجع به سند حسابداری
    
    # حساب
    account: ObjectId  # مرجع به حساب حسابداری
    
    # مبالغ
    debit: Decimal = Decimal('0.00')  # مبلغ بدهکار
    credit: Decimal = Decimal('0.00')  # مبلغ بستانکار
    
    # ارز (اگر چند ارزی باشد)
    currency: Optional[str] = None
    exchange_rate: Decimal = Decimal('1.00')  # نرخ تسعیر ارز
    base_currency_debit: Decimal = Decimal('0.00')  # مبلغ بدهکار به ارز پایه
    base_currency_credit: Decimal = Decimal('0.00')  # مبلغ بستانکار به ارز پایه
    
    # مرکز هزینه
    cost_center: Optional[ObjectId] = None  # مرجع به مرکز هزینه
    
    # توضیحات سطر
    description: Optional[str] = None
    
    # شرکت
    company: ObjectId
    
    # اطلاعات تاریخی
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class JournalEntryLines(ModelBase[JournalEntryLine]):
    """مدیریت مجموعه سطوح سند حسابداری"""

    collection_name = "journal_entry_lines"
    document_model = JournalEntryLine

    def __init__(self, request) -> None:
        super().__init__()
        self.request = request

    def boot_event(self, typ: str, old, new, session=None):
        """تریگر رویدادهای تغییرات"""
        ActivityService().handle(
            typ, old, new, self.request, self.collection_name, session
        )

    def get_lines_by_entry(self, entry_id: ObjectId) -> list:
        """دریافت تمام سطوح یک سند حسابداری"""
        return self.where({"journal_entry": entry_id}).get()

    def get_account_entries(self, account_id: ObjectId, start_date: datetime = None, end_date: datetime = None) -> list:
        """دریافت تمام اسناد مربوط به یک حساب در بازه زمانی"""
        query = {"account": account_id}
        if start_date and end_date:
            query["created_at"] = {"$gte": start_date, "$lte": end_date}
        return self.where(query).get()


class JournalEntry(ReModel):
    """
    مدل سند حسابداری (Journal Entry)
    سند اصلی که تراکنش‌های حسابداری را ثبت می‌کند
    """

    _id: ObjectId

    # شماره و کد سند
    voucher_no: str  # شماره سند (منحصر به فرد)
    voucher_type: str = "JV"  # نوع سند (JV=Journal, PV=Payment, RV=Receipt, etc.)
    
    # تاریخ
    posting_date: datetime  # تاریخ ثبت سند
    transaction_date: Optional[datetime] = None  # تاریخ معامله
    
    # دوره مالی
    fiscal_year: ObjectId  # مرجع به سال مالی
    period: Optional[int] = None  # دوره (ماه)
    
    # وضعیت
    status: str = "Draft"  # Draft, Submitted, Cancelled, Amended
    is_system_entry: bool = False  # آیا سند سیستمی است؟
    is_reversed: bool = False  # آیا سند معکوس شده است؟
    reversal_of: Optional[ObjectId] = None  # مرجع به سند اصلی (اگر معکوس باشد)
    
    # توضیحات
    user_remark: Optional[str] = None  # توضیحات کاربر
    narration: Optional[str] = None  # شرح سند
    
    # شرکت و واحد کسب و کار
    company: ObjectId
    cost_center: Optional[ObjectId] = None  # مرکز هزینه پیش‌فرض
    
    # ارز و نرخ تسعیر
    currency: Optional[str] = None
    exchange_rate: Decimal = Decimal('1.00')
    
    # مبالغ کل
    total_debit: Decimal = Decimal('0.00')
    total_credit: Decimal = Decimal('0.00')
    difference: Decimal = Decimal('0.00')  # تفاوت بدهکار و بستانکار (باید صفر باشد)
    
    # سطوح سند
    lines: List[JournalEntryLine] = []
    
    # تاییدیه
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    posted_by: Optional[str] = None
    posted_at: Optional[datetime] = None
    
    # اطلاعات تاریخی
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class JournalEntries(ModelBase[JournalEntry]):
    """مدیریت مجموعه اسناد حسابداری"""

    collection_name = "journal_entries"
    document_model = JournalEntry

    def __init__(self, request) -> None:
        super().__init__()
        self.request = request

    def boot_event(self, typ: str, old, new, session=None):
        """تریگر رویدادهای تغییرات"""
        ActivityService().handle(
            typ, old, new, self.request, self.collection_name, session
        )

    def validate_entry_balance(self, lines: list) -> bool:
        """بررسی تراز بودن سند (مجموع بدهکار = مجموع بستانکار)"""
        total_debit = sum(line.get('debit', Decimal('0.00')) for line in lines)
        total_credit = sum(line.get('credit', Decimal('0.00')) for line in lines)
        return total_debit == total_credit

    def get_entries_by_period(self, fiscal_year_id: ObjectId, period: int = None) -> list:
        """دریافت اسناد یک دوره مالی"""
        query = {"fiscal_year": fiscal_year_id, "status": "Submitted"}
        if period:
            query["period"] = period
        return self.where(query).get()

    def get_pending_entries(self, company_id: ObjectId) -> list:
        """دریافت اسناد در وضعیت پیش‌نویس"""
        return self.where({"company": company_id, "status": "Draft"}).get()


class CostCenter(ReModel):
    """
    مدل مرکز هزینه (Cost Center)
    برای ردیابی هزینه‌ها و درآمدها به تفکیک مراکز سازمانی
    """

    _id: ObjectId

    # اطلاعات پایه
    cost_center_code: str  # کد مرکز هزینه
    cost_center_name: str  # نام مرکز هزینه
    cost_center_name_en: Optional[str] = None
    
    # ساختار درختی
    parent_cost_center: Optional[ObjectId] = None
    level: int = 1
    is_group: bool = False
    
    # وضعیت
    is_active: bool = True
    
    # شرکت
    company: ObjectId
    
    # مسئول مرکز هزینه
    manager: Optional[str] = None  # شناسه کاربری مدیر
    
    # توضیحات
    description: Optional[str] = None
    
    # اطلاعات تاریخی
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class CostCenters(ModelBase[CostCenter]):
    """مدیریت مجموعه مراکز هزینه"""

    collection_name = "cost_centers"
    document_model = CostCenter

    def __init__(self, request) -> None:
        super().__init__()
        self.request = request

    def boot_event(self, typ: str, old, new, session=None):
        """تریگر رویدادهای تغییرات"""
        ActivityService().handle(
            typ, old, new, self.request, self.collection_name, session
        )


class FiscalYear(ReModel):
    """
    مدل سال مالی (Fiscal Year)
    تعریف دوره‌های مالی برای شرکت‌ها
    """

    _id: ObjectId

    # اطلاعات پایه
    year_name: str  # نام سال مالی (مثلاً "1403")
    year_start_date: datetime  # تاریخ شروع
    year_end_date: datetime  # تاریخ پایان
    
    # وضعیت
    is_active: bool = True
    is_closed: bool = False  # آیا سال بسته شده است؟
    
    # شرکت
    company: ObjectId
    
    # دوره‌ها (ماه‌ها)
    periods: List[dict] = []  # [{"name": "Month 1", "start_date": ..., "end_date": ...}, ...]
    
    # تنظیمات
    allow_posting_to_closed_periods: bool = False
    
    # اطلاعات تاریخی
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class FiscalYears(ModelBase[FiscalYear]):
    """مدیریت مجموعه سال‌های مالی"""

    collection_name = "fiscal_years"
    document_model = FiscalYear

    def __init__(self, request) -> None:
        super().__init__()
        self.request = request

    def boot_event(self, typ: str, old, new, session=None):
        """تریگر رویدادهای تغییرات"""
        ActivityService().handle(
            typ, old, new, self.request, self.collection_name, session
        )

    def get_current_fiscal_year(self, company_id: ObjectId) -> dict:
        """دریافت سال مالی جاری برای یک شرکت"""
        today = datetime.now()
        return self.where({
            "company": company_id,
            "year_start_date": {"$lte": today},
            "year_end_date": {"$gte": today},
            "is_active": True
        }).first()


class Currency(ReModel):
    """
    مدل ارز (Currency)
    تعریف ارزهای مختلف و نرخ تسعیر آن‌ها
    """

    _id: ObjectId

    # اطلاعات پایه
    currency_code: str  # کد ارز (ISO 4217) - مثلاً USD, EUR, IRR
    currency_name: str  # نام ارز
    currency_name_en: Optional[str] = None
    
    # نماد و فرمت
    symbol: Optional[str] = None  # نماد ارز (مثلاً $, €, ﷼)
    symbol_on_right: bool = False  # آیا نماد در سمت راست قرار گیرد؟
    number_format: Optional[str] = None  # فرمت نمایش اعداد
    
    # دقت اعشار
    decimal_places: int = 2
    
    # وضعیت
    is_active: bool = True
    
    # شرکت (اگر ارز خاص شرکت باشد)
    company: Optional[ObjectId] = None
    
    # اطلاعات تاریخی
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class Currencies(ModelBase[Currency]):
    """مدیریت مجموعه ارزها"""

    collection_name = "currencies"
    document_model = Currency

    def __init__(self, request) -> None:
        super().__init__()
        self.request = request

    def boot_event(self, typ: str, old, new, session=None):
        """تریگر رویدادهای تغییرات"""
        ActivityService().handle(
            typ, old, new, self.request, self.collection_name, session
        )

    def get_exchange_rate(self, from_currency: str, to_currency: str, date: datetime = None) -> Decimal:
        """دریافت نرخ تسعیر بین دو ارز"""
        # این متد نیاز به جدول ExchangeRate دارد که در آینده اضافه می‌شود
        return Decimal('1.00')
