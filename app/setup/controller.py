from bson import ObjectId
from decimal import Decimal
from datetime import datetime

from renus.core.request import Request
from renus.core.response import JsonResponse
from renus.core.validation.validate import Validate, vr

from app.setup.model import (
    CompanySetups, CompanySetup,
    NumberSeriesManager, NumberSeries,
    TaxCategories, TaxCategory,
    PaymentTerms, PaymentTerm
)
from app.company.model import Companies, Company
from app.extension.codenus.table.model import Table


class CompanySetupController:
    """کنترلر مدیریت تنظیمات شرکت"""
    
    def __init__(self, request: Request) -> None:
        self.request = request

    def __inputs(self, id=None):
        return Validate(self.request.inputs).rules(
            {
                "company": [vr.Required, vr.ObjectId],
                "default_currency": [vr.String, vr.MaxLen(10)],
                "enable_multi_currency": [vr.Bool],
                "allow_negative_stock": [vr.Bool],
                "default_fiscal_year": [vr.ObjectId],
                "default_receivable_account": [vr.ObjectId],
                "default_payable_account": [vr.ObjectId],
                "default_income_account": [vr.ObjectId],
                "default_expense_account": [vr.ObjectId],
                "default_bank_account": [vr.ObjectId],
                "default_cash_account": [vr.ObjectId],
                "default_warehouse": [vr.ObjectId],
                "default_cost_center": [vr.ObjectId],
                "auto_numbering_enabled": [vr.Bool],
                "sales_invoice_prefix": [vr.String, vr.MaxLen(20)],
                "purchase_invoice_prefix": [vr.String, vr.MaxLen(20)],
                "sales_order_prefix": [vr.String, vr.MaxLen(20)],
                "purchase_order_prefix": [vr.String, vr.MaxLen(20)],
                "journal_entry_prefix": [vr.String, vr.MaxLen(20)],
                "stock_entry_prefix": [vr.String, vr.MaxLen(20)],
                "currency_precision": [vr.Integer, vr.Min(0), vr.Max(10)],
                "quantity_precision": [vr.Integer, vr.Min(0), vr.Max(10)],
                "max_discount_percentage": [vr.Decimal],
                "allow_overbilling": [vr.Bool],
                "is_active": [vr.Bool]
            }
        )

    def index(self):
        """دریافت لیست تنظیمات شرکت‌ها"""
        m = Table(CompanySetups(self.request))
        m.fields = {
            "_id": {"type": "r-text-input", "formInput": False},
            "company": {"type": "r-select"},
            "default_currency": {"type": "r-text-input"},
            "enable_multi_currency": {"type": "r-switch"},
            "is_active": {"type": "r-switch"},
            "updated_at": {"type": "r-time-ago", "formInput": False},
        }
        m.search_fields = ["company"]
        return JsonResponse(m.index())

    def store(self):
        """ایجاد تنظیمات جدید برای شرکت"""
        data = self.__inputs()
        
        # بررسی وجود تنظیمات برای این شرکت
        existing = CompanySetups(self.request).where({
            "company": data['company'],
            "is_active": True
        }).first()
        
        if existing:
            return JsonResponse({"msg": "setup_already_exists", "success": False}, 400)
        
        CompanySetups(self.request).create(data)
        return JsonResponse({"msg": "stored"})

    def update(self, id):
        """بروزرسانی تنظیمات شرکت"""
        data = self.__inputs(id)
        CompanySetups(self.request).where({"_id": id}).update(data)
        return JsonResponse({"msg": "updated"})

    def delete(self, id):
        """حذف تنظیمات شرکت"""
        CompanySetups(self.request).where({"_id": id}).update({"is_active": False})
        return JsonResponse({"msg": "deleted"})

    def show(self, id):
        """دریافت جزئیات تنظیمات شرکت"""
        setup = CompanySetups(self.request).where({"_id": id}).first()
        if not setup:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        return JsonResponse(setup)

    def get_by_company(self, company_id):
        """دریافت تنظیمات یک شرکت خاص"""
        setup = CompanySetups(self.request).get_company_setup(ObjectId(company_id))
        if not setup:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        return JsonResponse(setup)


class NumberSeriesController:
    """کنترلر مدیریت سریال شماره‌ها"""
    
    def __init__(self, request: Request) -> None:
        self.request = request

    def __inputs(self, id=None):
        return Validate(self.request.inputs).rules(
            {
                "series_name": [vr.Required, vr.String, vr.MaxLen(50)],
                "prefix": [vr.Required, vr.String, vr.MaxLen(20)],
                "current_value": [vr.Integer, vr.Min(0)],
                "digits": [vr.Integer, vr.Min(1), vr.Max(20)],
                "company": [vr.Required, vr.ObjectId],
                "is_active": [vr.Bool]
            }
        )

    def index(self):
        """دریافت لیست سریال‌ها"""
        m = Table(NumberSeriesManager(self.request))
        m.fields = {
            "_id": {"type": "r-text-input", "formInput": False},
            "series_name": {"type": "r-text-input"},
            "prefix": {"type": "r-text-input"},
            "current_value": {"type": "r-number-input"},
            "digits": {"type": "r-number-input"},
            "company": {"type": "r-select"},
            "is_active": {"type": "r-switch"},
        }
        m.search_fields = ["series_name", "prefix"]
        return JsonResponse(m.index())

    def store(self):
        """ایجاد سریال جدید"""
        data = self.__inputs()
        NumberSeriesManager(self.request).create(data)
        return JsonResponse({"msg": "stored"})

    def get_next(self, series_name, company_id):
        """دریافت شماره بعدی"""
        next_num = NumberSeriesManager(self.request).get_next_number(
            series_name, 
            ObjectId(company_id)
        )
        return JsonResponse({"next_number": next_num})


class TaxCategoryController:
    """کنترلر مدیریت دسته‌بندی‌های مالیاتی"""
    
    def __init__(self, request: Request) -> None:
        self.request = request

    def __inputs(self, id=None):
        return Validate(self.request.inputs).rules(
            {
                "category_code": [vr.Required, vr.String, vr.MaxLen(50)],
                "category_name": [vr.Required, vr.String, vr.MaxLen(200)],
                "category_name_en": [vr.String, vr.MaxLen(200)],
                "tax_rate": [vr.Required, vr.Decimal],
                "tax_type": [vr.String, vr.InList(["Sales", "Purchase", "Both"])],
                "company": [vr.Required, vr.ObjectId],
                "is_active": [vr.Bool]
            }
        )

    def index(self):
        """دریافت لیست دسته‌بندی‌های مالیاتی"""
        m = Table(TaxCategories(self.request))
        m.fields = {
            "_id": {"type": "r-text-input", "formInput": False},
            "category_code": {"type": "r-text-input"},
            "category_name": {"type": "r-text-input"},
            "tax_rate": {"type": "r-number-input"},
            "tax_type": {"type": "r-text-input"},
            "is_active": {"type": "r-switch"},
        }
        m.search_fields = ["category_code", "category_name"]
        return JsonResponse(m.index())

    def store(self):
        """ایجاد دسته‌بندی مالیاتی جدید"""
        data = self.__inputs()
        TaxCategories(self.request).create(data)
        return JsonResponse({"msg": "stored"})

    def update(self, id):
        """بروزرسانی دسته‌بندی مالیاتی"""
        data = self.__inputs(id)
        TaxCategories(self.request).where({"_id": id}).update(data)
        return JsonResponse({"msg": "updated"})

    def delete(self, id):
        """حذف دسته‌بندی مالیاتی"""
        TaxCategories(self.request).where({"_id": id}).delete()
        return JsonResponse({"msg": "deleted"})


class PaymentTermController:
    """کنترلر مدیریت شرایط پرداخت"""
    
    def __init__(self, request: Request) -> None:
        self.request = request

    def __inputs(self, id=None):
        return Validate(self.request.inputs).rules(
            {
                "term_code": [vr.Required, vr.String, vr.MaxLen(50)],
                "term_name": [vr.Required, vr.String, vr.MaxLen(200)],
                "term_name_en": [vr.String, vr.MaxLen(200)],
                "credit_days": [vr.Integer, vr.Min(0)],
                "discount_percentage": [vr.Decimal],
                "discount_days": [vr.Integer, vr.Min(0)],
                "description": [vr.String, vr.MaxLen(500)],
                "company": [vr.Required, vr.ObjectId],
                "is_active": [vr.Bool]
            }
        )

    def index(self):
        """دریافت لیست شرایط پرداخت"""
        m = Table(PaymentTerms(self.request))
        m.fields = {
            "_id": {"type": "r-text-input", "formInput": False},
            "term_code": {"type": "r-text-input"},
            "term_name": {"type": "r-text-input"},
            "credit_days": {"type": "r-number-input"},
            "discount_percentage": {"type": "r-number-input"},
            "is_active": {"type": "r-switch"},
        }
        m.search_fields = ["term_code", "term_name"]
        return JsonResponse(m.index())

    def store(self):
        """ایجاد شرط پرداخت جدید"""
        data = self.__inputs()
        PaymentTerms(self.request).create(data)
        return JsonResponse({"msg": "stored"})

    def update(self, id):
        """بروزرسانی شرط پرداخت"""
        data = self.__inputs(id)
        PaymentTerms(self.request).where({"_id": id}).update(data)
        return JsonResponse({"msg": "updated"})

    def delete(self, id):
        """حذف شرط پرداخت"""
        PaymentTerms(self.request).where({"_id": id}).delete()
        return JsonResponse({"msg": "deleted"})
