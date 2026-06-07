from datetime import datetime
from typing import List, Optional
from decimal import Decimal

from bson import ObjectId
from renus.core.model import ModelBase, ReModel

from app.extension.codenus.activity.service import ActivityService


class Company(ReModel):
    """
    مدل شرکت - هسته مرکزی سیستم
    تمام اسناد حسابداری، خرید، فروش و انبار به شرکت مرتبط هستند
    """

    _id: ObjectId

    # اطلاعات پایه
    company_name: str  # نام شرکت (فیلد اصلی)
    abbr: str  # مختصر نام شرکت
    company_type: Optional[str] = None  # نوع شرکت

    # اطلاعات تماس و آدرس
    phone: Optional[str] = None
    fax: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None

    # آدرس
    address_line_1: Optional[str] = None
    address_line_2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None

    # اطلاعات مالی
    default_currency: str = "IRR"  # واحد پول پیش‌فرض
    
    # === حساب‌های پیش‌فرض شرکت (اتصال به ماژول حسابداری) ===
    # این حساب‌ها برای ثبت خودکار اسناد حسابداری استفاده می‌شوند
    
    # حساب‌های دریافتنی/پرداختنی
    default_receivable_account: Optional[ObjectId] = None  # حساب دریافتنی پیش‌فرض (مشتریان)
    default_payable_account: Optional[ObjectId] = None  # حساب پرداختنی پیش‌فرض (تامین‌کنندگان)
    
    # حساب‌های نقد و بانک
    cash_account: Optional[ObjectId] = None  # حساب نقد
    bank_account: Optional[ObjectId] = None  # حساب بانک پیش‌فرض
    
    # حساب‌های درآمد و هزینه
    default_income_account: Optional[ObjectId] = None  # حساب درآمد پیش‌فرض
    default_expense_account: Optional[ObjectId] = None  # حساب هزینه پیش‌فرض
    
    # حساب‌های موجودی کالا
    stock_account: Optional[ObjectId] = None  # حساب موجودی کالا
    stock_received_but_not_billed: Optional[ObjectId] = None  # کالای دریافتی chưa فاکتور
    default_purchase_account: Optional[ObjectId] = None  # حساب خرید پیش‌فرض
    default_sales_account: Optional[ObjectId] = None  # حساب فروش پیش‌فرض
    
    # حساب‌های مالیاتی
    cost_center: Optional[ObjectId] = None  # مرکز هزینه پیش‌فرض
    
    # تنظیمات حسابداری
    enable_perpetual_inventory: bool = True  # فعال‌سازی موجودی دائمی (ثبت خودکار سند حسابداری)
    accounting_year_start: Optional[str] = None
    accounting_year_end: Optional[str] = None

    # اطلاعات مالیاتی
    tax_id: Optional[str] = None  # شماره مالیاتی/شناسه ملی
    registration_number: Optional[str] = None  # شماره ثبت

    # وضعیت
    description: Optional[str] = None
    is_active: bool = True

    # اطلاعات تاریخی
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class Companies(ModelBase[Company]):
    """مدیریت مجموعه شرکت‌ها"""

    collection_name = "companies"
    document_model = Company

    def __init__(self, request) -> None:
        super().__init__()
        self.request = request

    def boot_event(self, typ: str, old, new, session=None):
        """تریگر رویدادهای تغییرات"""
        ActivityService().handle(
            typ, old, new, self.request, self.collection_name, session
        )

    def get_default_accounts(self, company_id: ObjectId) -> dict:
        """دریافت حساب‌های پیش‌فرض شرکت برای ثبت سند"""
        company = self.where({"_id": self.convert_id(company_id)}).first()
        if not company:
            raise ValueError("Company not found")
        
        return {
            "receivable_account": company.get("default_receivable_account"),
            "payable_account": company.get("default_payable_account"),
            "cash_account": company.get("cash_account"),
            "bank_account": company.get("bank_account"),
            "income_account": company.get("default_income_account"),
            "expense_account": company.get("default_expense_account"),
            "stock_account": company.get("stock_account"),
            "purchase_account": company.get("default_purchase_account"),
            "sales_account": company.get("default_sales_account"),
            "cost_center": company.get("cost_center"),
        }
