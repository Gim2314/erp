from datetime import datetime
from typing import List, Optional
from decimal import Decimal

from bson import ObjectId
from renus.core.model import ModelBase, ReModel

from app.extension.codenus.activity.service import ActivityService


class CompanySetup(ReModel):
    """
    مدل تنظیمات شرکت
    پیکربندی اولیه و پارامترهای سیستم برای هر شرکت
    """
    
    _id: ObjectId
    
    company: ObjectId  # مرجع به شرکت
    
    # تنظیمات حسابداری
    default_currency: str = "IRR"  # ارز پیش‌فرض
    enable_multi_currency: bool = False  # فعال‌سازی چند ارزی
    allow_negative_stock: bool = False  # اجازه موجودی منفی
    
    # سال مالی پیش‌فرض
    default_fiscal_year: Optional[ObjectId] = None
    
    # حساب‌های پیش‌فرض
    default_receivable_account: Optional[ObjectId] = None  # حساب دریافتنی پیش‌فرض
    default_payable_account: Optional[ObjectId] = None  # حساب پرداختنی پیش‌فرض
    default_income_account: Optional[ObjectId] = None  # حساب درآمد پیش‌فرض
    default_expense_account: Optional[ObjectId] = None  # حساب هزینه پیش‌فرض
    default_bank_account: Optional[ObjectId] = None  # حساب بانکی پیش‌فرض
    default_cash_account: Optional[ObjectId] = None  # حساب نقد پیش‌فرض
    
    # انبار پیش‌فرض
    default_warehouse: Optional[ObjectId] = None
    
    # مرکز هزینه پیش‌فرض
    default_cost_center: Optional[ObjectId] = None
    
    # تنظیمات شماره‌گذاری خودکار
    auto_numbering_enabled: bool = True
    sales_invoice_prefix: str = "SI-"
    purchase_invoice_prefix: str = "PI-"
    sales_order_prefix: str = "SO-"
    purchase_order_prefix: str = "PO-"
    journal_entry_prefix: str = "JE-"
    stock_entry_prefix: str = "SE-"
    
    # دقت اعشار
    currency_precision: int = 2
    quantity_precision: int = 4
    
    # محدودیت‌ها
    max_discount_percentage: Decimal = Decimal('100.00')
    allow_overbilling: bool = False
    
    # وضعیت
    is_active: bool = True
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class CompanySetups(ModelBase[CompanySetup]):
    collection_name = "company_setups"
    document_model = CompanySetup
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)
    
    def get_company_setup(self, company_id: ObjectId) -> dict:
        """دریافت تنظیمات یک شرکت"""
        return self.where({"company": company_id, "is_active": True}).first()


class NumberSeries(ReModel):
    """
    مدل سریال شماره‌ها برای تولید خودکار شماره اسناد
    """
    
    _id: ObjectId
    
    series_name: str  # نام سری (مثلاً "sales-invoice")
    prefix: str  # پیشوند (مثلاً "SI-")
    current_value: int = 0  # مقدار فعلی
    digits: int = 5  # تعداد ارقام
    
    company: ObjectId
    
    is_active: bool = True
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class NumberSeriesManager(ModelBase[NumberSeries]):
    collection_name = "number_series"
    document_model = NumberSeries
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)
    
    def get_next_number(self, series_name: str, company_id: ObjectId) -> str:
        """دریافت شماره بعدی از یک سری"""
        series = self.where({
            "series_name": series_name,
            "company": company_id,
            "is_active": True
        }).first()
        
        if not series:
            # ایجاد سری جدید اگر وجود نداشته باشد
            series_data = {
                "series_name": series_name,
                "prefix": series_name.upper()[:2] + "-",
                "current_value": 0,
                "digits": 5,
                "company": company_id
            }
            series_id = self.create(series_data)
            series = self.where({"_id": series_id}).first()
        
        # افزایش شمارنده
        new_value = series.get('current_value', 0) + 1
        self.where({"_id": series["_id"]}).update({"current_value": new_value})
        
        # فرمت‌دهی شماره
        number_str = str(new_value).zfill(series.get('digits', 5))
        return f"{series.get('prefix', '')}{number_str}"


class TaxCategory(ReModel):
    """
    دسته‌بندی مالیاتی
    """
    
    _id: ObjectId
    
    category_code: str
    category_name: str
    category_name_en: Optional[str] = None
    
    tax_rate: Decimal = Decimal('0.00')  # نرخ مالیات
    tax_type: str = "Sales"  # Sales, Purchase, Both
    
    company: ObjectId
    is_active: bool = True
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class TaxCategories(ModelBase[TaxCategory]):
    collection_name = "tax_categories"
    document_model = TaxCategory
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)


class PaymentTerm(ReModel):
    """
    شرایط پرداخت
    """
    
    _id: ObjectId
    
    term_code: str
    term_name: str
    term_name_en: Optional[str] = None
    
    credit_days: int = 0  # روزهای اعتبار
    discount_percentage: Decimal = Decimal('0.00')  # درصد تخفیف
    discount_days: int = 0  # روزهای تخفیف
    
    description: Optional[str] = None
    
    company: ObjectId
    is_active: bool = True
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class PaymentTerms(ModelBase[PaymentTerm]):
    collection_name = "payment_terms"
    document_model = PaymentTerm
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)
