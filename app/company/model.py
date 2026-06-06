from datetime import datetime
from typing import List, Optional

from bson import ObjectId
from renus.core.model import ModelBase, ReModel

from app.extension.codenus.activity.service import ActivityService


class Company(ReModel):
    """Model برای Company - نمایندگی شرکت"""

    _id: ObjectId

    # اطلاعات پایه
    company_name: str  # نام شرکت (فیلد اصلی)
    abbr: str  # مختصر نام شرکت
    company_type: Optional[str] = (
        None  # نوع شرکت (Sole Proprietor, Partnership, PVT LTD, etc.)
    )

    # اطلاعات تماس و آدرس
    phone: Optional[str] = None  # شماره تلفن
    fax: Optional[str] = None  # شماره فکس
    email: Optional[str] = None  # ایمیل شرکت
    website: Optional[str] = None  # وبسایت شرکت

    # آدرس و موقعیت
    address_line_1: Optional[str] = None  # خط اول آدرس
    address_line_2: Optional[str] = None  # خط دوم آدرس
    city: Optional[str] = None  # شهر
    state: Optional[str] = None  # استان/ایالت
    postal_code: Optional[str] = None  # کد پستی
    country: Optional[str] = None  # کشور

    # اطلاعات مالی
    default_currency: str = "USD"  # واحد پول پیش‌فرض
    cost_center: Optional[str] = None  # مرکز هزینه پیش‌فرض
    default_finance_book: Optional[str] = None  # دفتر مالی پیش‌فرض

    # تنظیمات حسابداری
    enable_perpetual_inventory: bool = False  # فعال‌سازی موجودی دائمی
    accounting_year_start: Optional[str] = None  # شروع سال مالی
    accounting_year_end: Optional[str] = None  # پایان سال مالی

    # اطلاعات مالیاتی
    tax_id: Optional[str] = None  # شماره مالیاتی/شناسه ملی
    registration_number: Optional[str] = None  # شماره ثبت

    # تنظیمات خصوصی
    description: Optional[str] = None  # شرح/توضیحات
    is_active: bool = True  # وضعیت فعال/غیرفعال

    # اطلاعات تاریخی و ردگیری
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None  # ایدی کاربری که ایجاد کرد
    updated_by: Optional[str] = None  # ایدی کاربری که آخرین تغییر را انجام داد


class Companies(ModelBase[Company]):
    """Model برای مجموعه Companies"""

    collection_name = "company"
    document_model = Company

    def __init__(self, request) -> None:
        super().__init__()
        self.request = request

    def boot_event(self, typ: str, old, new, session=None):
        """تریگر رویدادهای تغییرات"""
        ActivityService().handle(
            typ, old, new, self.request, self.collection_name, session
        )
