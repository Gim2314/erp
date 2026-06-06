"""
Accounts Module Models
حسابداری - مدل‌های حساب‌ها، مراکز هزینه و دفاتر یومیه
"""

from datetime import datetime
from typing import List, Optional

from bson import ObjectId
from renus.core.model import ModelBase, ReModel

from app.extension.codenus.activity.service import ActivityService


class Account(ReModel):
    """Account Model - مدل حساب"""

    _id: ObjectId

    # Basic Information
    account_name: str  # نام حساب (الزامی)
    account_number: Optional[str] = None  # شماره حساب
    account_type: Optional[str] = None  # نوع حساب (Bank, Cash, etc.)
    root_type: Optional[str] = None  # Asset/Liability/Income/Expense/Equity
    is_group: bool = False  # آیا گروپ است
    parent_account: Optional[str] = None  # حساب والد (برای درخت)

    # Company Reference
    company: str  # شرکت (الزامی)

    # Currency and Account Settings
    account_currency: Optional[str] = None  # واحد پول حساب
    freeze_account: bool = False  # آیا حساب منجمد است
    disabled: bool = False  # آیا غیرفعال است

    # Additional Fields
    description: Optional[str] = None  # توضیح حساب
    opening_balance: float = 0.0  # موجودی افتتاحی
    accumulated_balance: float = 0.0  # موجودی تجمعی

    # Tracking
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class Accounts(ModelBase[Account]):
    """Model برای مجموعه Accounts"""

    collection_name = "account"
    document_model = Account

    def __init__(self, request) -> None:
        super().__init__()
        self.request = request

    def boot_event(self, typ: str, old, new, session=None):
        """تریگر رویدادهای تغییرات"""
        ActivityService().handle(
            typ, old, new, self.request, self.collection_name, session
        )


class CostCenter(ReModel):
    """CostCenter Model - مدل مرکز هزینه"""

    _id: ObjectId

    # Basic Information
    cost_center_name: str  # نام مرکز هزینه (الزامی)
    cost_center_code: Optional[str] = None  # کد مرکز هزینه
    is_group: bool = False  # آیا گروپ است
    parent_cost_center: Optional[str] = None  # مرکز هزینه والد (برای درخت)

    # Company Reference
    company: str  # شرکت (الزامی)

    # Status
    disabled: bool = False  # آیا غیرفعال است

    # Description
    description: Optional[str] = None  # توضیح

    # Tracking
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class CostCenters(ModelBase[CostCenter]):
    """Model برای مجموعه CostCenters"""

    collection_name = "cost_center"
    document_model = CostCenter

    def __init__(self, request) -> None:
        super().__init__()
        self.request = request

    def boot_event(self, typ: str, old, new, session=None):
        """تریگر رویدادهای تغییرات"""
        ActivityService().handle(
            typ, old, new, self.request, self.collection_name, session
        )


class JournalEntry(ReModel):
    """JournalEntry Model - مدل دفتر یومیه"""

    _id: ObjectId

    # Basic Information
    company: str  # شرکت (الزامی)
    posting_date: str  # تاریخ ثبت (الزامی) - YYYY-MM-DD
    docstatus: int = 0  # 0=Draft, 1=Submitted, 2=Cancelled

    # Details
    user_remark: Optional[str] = None  # یادداشت کاربر
    custom_remark: Optional[str] = None  # یادداشت سفارشی
    reference_document: Optional[str] = None  # مرجع سند

    # Entries
    entries: List[dict] = []  # لیست ورودی‌ها (حساب، بدهکار، بستانکار)

    # Totals
    total_debit: float = 0.0  # مجموع بدهکار
    total_credit: float = 0.0  # مجموع بستانکار

    # Status
    submitted_on: Optional[str] = None  # تاریخ تایید
    cancelled_on: Optional[str] = None  # تاریخ لغو

    # Tracking
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None
    submitted_by: Optional[str] = None


class JournalEntries(ModelBase[JournalEntry]):
    """Model برای مجموعه JournalEntries"""

    collection_name = "journal_entry"
    document_model = JournalEntry

    def __init__(self, request) -> None:
        super().__init__()
        self.request = request

    def boot_event(self, typ: str, old, new, session=None):
        """تریگر رویدادهای تغییرات"""
        ActivityService().handle(
            typ, old, new, self.request, self.collection_name, session
        )


class GLEntry(ReModel):
    """GLEntry Model - مدل دفتر کل (General Ledger)"""

    _id: ObjectId

    # Reference Information
    journal_entry: Optional[str] = None  # ارجاع به یومیه
    reference_type: Optional[str] = None  # نوع مرجع (Invoice, etc.)
    reference_number: Optional[str] = None  # شماره مرجع

    # Account Information
    account: str  # حساب (الزامی)
    company: str  # شرکت (الزامی)

    # Amount Information
    debit: float = 0.0  # بدهکار
    credit: float = 0.0  # بستانکار

    # Dates
    posting_date: str  # تاریخ ثبت - YYYY-MM-DD
    transaction_date: Optional[str] = None  # تاریخ معامله

    # Cost Center Reference
    cost_center: Optional[str] = None  # مرکز هزینه

    # Balance
    balance: float = 0.0  # موجودی

    # Status
    docstatus: int = 0  # 0=Draft, 1=Posted, 2=Cancelled

    # Tracking
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None


class GLEntries(ModelBase[GLEntry]):
    """Model برای مجموعه GLEntries"""

    collection_name = "gl_entry"
    document_model = GLEntry

    def __init__(self, request) -> None:
        super().__init__()
        self.request = request

    def boot_event(self, typ: str, old, new, session=None):
        """تریگر رویدادهای تغییرات"""
        ActivityService().handle(
            typ, old, new, self.request, self.collection_name, session
        )
