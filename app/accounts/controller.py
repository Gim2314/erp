from bson import ObjectId
from decimal import Decimal
from datetime import datetime

from renus.core.request import Request
from renus.core.response import JsonResponse
from renus.core.validation.validate import Validate, vr

from app.accounts.model import (
    Accounts, Account,
    JournalEntries, JournalEntry,
    JournalEntryLines, JournalEntryLine,
    CostCenters, CostCenter,
    FiscalYears, FiscalYear,
    Currencies, Currency
)
from app.accounts.service import AccountingService
from app.extension.codenus.table.model import Table


class JournalEntryController:
    """کنترلر مدیریت اسناد حسابداری"""

    def __init__(self, request: Request) -> None:
        self.request = request
        self.journal_entries = JournalEntries(request)
        self.accounting_service = AccountingService(request)

    def __inputs(self, id=None):
        return Validate(self.request.inputs).rules(
            {
                "voucher_type": [vr.Required, vr.String, vr.MaxLen(10)],
                "posting_date": [vr.Required, vr.Date],
                "narration": [vr.String, vr.MaxLen(500)],
                "fiscal_year": [vr.ObjectId],
                "cost_center": [vr.ObjectId],
                "company": [vr.Required, vr.ObjectId],
                "lines": [vr.Required, vr.List]
            }
        )

    def index(self):
        """لیست اسناد حسابداری"""
        query = {}
        
        company = self.request.get("company")
        if company:
            query["company"] = ObjectId(company)
        
        voucher_type = self.request.get("voucher_type")
        if voucher_type:
            query["voucher_type"] = voucher_type
        
        status = self.request.get("status")
        if status:
            query["status"] = status
        
        entries = self.journal_entries.where(query).get()
        return JsonResponse(entries)

    def show(self, id: str):
        """نمایش جزئیات یک سند"""
        entry = self.journal_entries.where({"_id": ObjectId(id)}).first()
        if not entry:
            return JsonResponse({"error": "سند یافت نشد"}, status=404)
        
        # دریافت سطوح سند
        lines = JournalEntryLines(self.request).where({"journal_entry": ObjectId(id)}).get()
        entry["lines"] = lines
        
        return JsonResponse(entry)

    def store(self):
        """ایجاد سند حسابداری جدید"""
        validation = self.__inputs()
        
        if validation.fails():
            return JsonResponse(validation.errors(), status=422)
        
        data = validation.validated_data()
        
        try:
            entry_id = self.accounting_service.create_journal_entry(
                company_id=data["company"],
                voucher_type=data["voucher_type"],
                posting_date=data["posting_date"],
                lines=data["lines"],
                narration=data.get("narration", ""),
                fiscal_year_id=data.get("fiscal_year"),
                cost_center_id=data.get("cost_center")
            )
            
            return JsonResponse({
                "message": "سند حسابداری با موفقیت ثبت شد",
                "entry_id": str(entry_id)
            }, status=201)
            
        except ValueError as e:
            return JsonResponse({"error": str(e)}, status=422)

    def cancel(self, id: str):
        """ابطال سند حسابداری"""
        inputs = Validate(self.request.inputs).rules({
            "reason": [vr.String, vr.MaxLen(500)]
        })
        
        if inputs.fails():
            return JsonResponse(inputs.errors(), status=422)
        
        reason = inputs.validated_data().get("reason", "")
        
        try:
            reversed_entry_id = self.accounting_service.cancel_journal_entry(
                entry_id=ObjectId(id),
                reason=reason
            )
            
            return JsonResponse({
                "message": "سند با موفقیت ابطال شد",
                "reversed_entry_id": str(reversed_entry_id)
            })
            
        except ValueError as e:
            return JsonResponse({"error": str(e)}, status=422)

    def get_ledger(self, account_id: str):
        """دریافت دفتر کل یک حساب"""
        inputs = Validate(self.request.inputs).rules({
            "start_date": [vr.Date],
            "end_date": [vr.Date],
            "company": [vr.ObjectId]
        })
        
        if inputs.fails():
            return JsonResponse(inputs.errors(), status=422)
        
        data = inputs.validated_data()
        
        ledger = self.accounting_service.get_account_ledger(
            account_id=ObjectId(account_id),
            start_date=data.get("start_date"),
            end_date=data.get("end_date"),
            company_id=data.get("company")
        )
        
        return JsonResponse(ledger)


class AccountController:
    """کنترلر مدیریت حساب‌های حسابداری"""
    
    def __init__(self, request: Request) -> None:
        self.request = request

    def __inputs(self, id=None):
        return Validate(self.request.inputs).rules(
            {
                "account_code": [vr.Required, vr.String, vr.MaxLen(50), vr.Unique(Accounts(self.request), "account_code", id)],
                "account_name": [vr.Required, vr.String, vr.MaxLen(200)],
                "account_name_en": [vr.String, vr.MaxLen(200)],
                "account_type": [vr.Required, vr.String, vr.InList(["Asset", "Liability", "Equity", "Income", "Expense"])],
                "account_group": [vr.String, vr.MaxLen(100)],
                "level": [vr.Required, vr.Integer, vr.Min(1), vr.Max(10)],
                "parent_account": [vr.ObjectId],
                "is_active": [vr.Bool],
                "is_group": [vr.Bool],
                "is_bank_account": [vr.Bool],
                "is_cash_account": [vr.Bool],
                "bank_name": [vr.String, vr.MaxLen(100)],
                "bank_account_number": [vr.String, vr.MaxLen(50)],
                "bank_branch": [vr.String, vr.MaxLen(100)],
                "iban": [vr.String, vr.MaxLen(34)],
                "currency": [vr.String, vr.MaxLen(10)],
                "company": [vr.Required, vr.ObjectId],
                "description": [vr.String, vr.MaxLen(500)]
            }
        )

    def index(self):
        """دریافت لیست حساب‌ها"""
        m = Table(Accounts(self.request))
        m.fields = {
            "_id": {"type": "r-text-input", "formInput": False},
            "account_code": {"type": "r-text-input", "props": {"rules": ["required", "max_len:50"]}},
            "account_name": {"type": "r-text-input", "props": {"rules": ["required", "max_len:200"]}},
            "account_type": {"type": "r-select", "props": {"options": ["Asset", "Liability", "Equity", "Income", "Expense"]}},
            "level": {"type": "r-number-input", "props": {"rules": ["required", "min:1", "max:10"]}},
            "is_active": {"type": "r-switch"},
            "is_group": {"type": "r-switch", "formInput": False},
            "updated_at": {"type": "r-time-ago", "formInput": False, "label": "آخرین بروزرسانی"},
        }
        m.search_fields = ["account_code", "account_name", "account_type"]
        return JsonResponse(m.index())

    def store(self):
        """ایجاد حساب جدید"""
        data = self.__inputs()
        Accounts(self.request).create(data)
        return JsonResponse({"msg": "stored"})

    def update(self, id):
        """بروزرسانی حساب"""
        data = self.__inputs(id)
        Accounts(self.request).where({"_id": id}).update(data)
        return JsonResponse({"msg": "updated"})

    def delete(self, id):
        """حذف حساب"""
        Accounts(self.request).where({"_id": id}).delete()
        return JsonResponse({"msg": "deleted"})

    def show(self, id):
        """دریافت جزئیات حساب"""
        account = Accounts(self.request).where({"_id": id}).first()
        if not account:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        return JsonResponse(account)

    def get_tree(self, company_id):
        """دریافت ساختار درختی حساب‌ها"""
        tree = Accounts(self.request).get_account_tree(ObjectId(company_id))
        return JsonResponse(tree)

    def get_by_type(self, account_type):
        """دریافت حساب‌ها بر اساس نوع"""
        accounts = Accounts(self.request).where({"account_type": account_type}).get()
        return JsonResponse(accounts)


class JournalEntryController:
    """کنترلر مدیریت اسناد حسابداری"""
    
    def __init__(self, request: Request) -> None:
        self.request = request

    def __inputs(self, id=None):
        return Validate(self.request.inputs).rules(
            {
                "voucher_no": [vr.Required, vr.String, vr.MaxLen(50), vr.Unique(JournalEntries(self.request), "voucher_no", id)],
                "voucher_type": [vr.Required, vr.String, vr.MaxLen(10)],
                "posting_date": [vr.Required, vr.Date],
                "transaction_date": [vr.Date],
                "fiscal_year": [vr.Required, vr.ObjectId],
                "period": [vr.Integer, vr.Min(1), vr.Max(13)],
                "status": [vr.String, vr.InList(["Draft", "Submitted", "Cancelled", "Amended"])],
                "user_remark": [vr.String, vr.MaxLen(500)],
                "narration": [vr.String, vr.MaxLen(1000)],
                "company": [vr.Required, vr.ObjectId],
                "cost_center": [vr.ObjectId],
                "currency": [vr.String, vr.MaxLen(10)],
                "exchange_rate": [vr.Decimal],
                "lines": [vr.Required, vr.List],
            }
        )

    def index(self):
        """دریافت لیست اسناد حسابداری"""
        m = Table(JournalEntries(self.request))
        m.fields = {
            "_id": {"type": "r-text-input", "formInput": False},
            "voucher_no": {"type": "r-text-input", "props": {"rules": ["required"]}},
            "voucher_type": {"type": "r-text-input"},
            "posting_date": {"type": "r-date-input"},
            "status": {"type": "r-select", "props": {"options": ["Draft", "Submitted", "Cancelled", "Amended"]}},
            "total_debit": {"type": "r-number-input", "formInput": False},
            "total_credit": {"type": "r-number-input", "formInput": False},
            "updated_at": {"type": "r-time-ago", "formInput": False},
        }
        m.search_fields = ["voucher_no", "voucher_type", "status"]
        return JsonResponse(m.index())

    def store(self):
        """ایجاد سند حسابداری جدید"""
        data = self.__inputs()
        
        # بررسی تراز بودن سند
        lines = data.get('lines', [])
        if not JournalEntries(self.request).validate_entry_balance(lines):
            return JsonResponse({"msg": "entry_not_balanced", "success": False}, 400)
        
        # محاسبه مجموع بدهکار و بستانکار
        total_debit = sum(Decimal(str(line.get('debit', 0))) for line in lines)
        total_credit = sum(Decimal(str(line.get('credit', 0))) for line in lines)
        
        data['total_debit'] = total_debit
        data['total_credit'] = total_credit
        data['difference'] = total_debit - total_credit
        
        # ایجاد سند اصلی
        entry_id = JournalEntries(self.request).create(data)
        
        # ایجاد سطوح سند
        for line in lines:
            line['journal_entry'] = entry_id
            line['company'] = data['company']
            JournalEntryLines(self.request).create(line)
        
        return JsonResponse({"msg": "stored", "entry_id": str(entry_id)})

    def update(self, id):
        """بروزرسانی سند حسابداری"""
        data = self.__inputs(id)
        
        # فقط اسناد پیش‌نویس قابل بروزرسانی هستند
        entry = JournalEntries(self.request).where({"_id": ObjectId(id)}).first()
        if entry and entry.get('status') != 'Draft':
            return JsonResponse({"msg": "cannot_update_submitted_entry", "success": False}, 400)
        
        JournalEntries(self.request).where({"_id": ObjectId(id)}).update(data)
        return JsonResponse({"msg": "updated"})

    def delete(self, id):
        """حذف سند حسابداری"""
        entry = JournalEntries(self.request).where({"_id": ObjectId(id)}).first()
        if entry and entry.get('status') != 'Draft':
            return JsonResponse({"msg": "cannot_delete_submitted_entry", "success": False}, 400)
        
        # حذف سطوح سند
        JournalEntryLines(self.request).where({"journal_entry": ObjectId(id)}).delete()
        # حذف سند اصلی
        JournalEntries(self.request).where({"_id": ObjectId(id)}).delete()
        return JsonResponse({"msg": "deleted"})

    def show(self, id):
        """دریافت جزئیات سند با سطوح"""
        entry = JournalEntries(self.request).where({"_id": ObjectId(id)}).first()
        if not entry:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        
        # دریافت سطوح سند
        lines = JournalEntryLines(self.request).where({"journal_entry": ObjectId(id)}).get()
        entry['lines'] = lines
        
        return JsonResponse(entry)

    def submit(self, id):
        """ثبت نهایی سند حسابداری"""
        entry = JournalEntries(self.request).where({"_id": ObjectId(id)}).first()
        if not entry:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        
        if entry.get('status') != 'Draft':
            return JsonResponse({"msg": "only_draft_can_be_submitted", "success": False}, 400)
        
        # بررسی مجدد تراز
        lines = JournalEntryLines(self.request).where({"journal_entry": ObjectId(id)}).get()
        if not JournalEntries(self.request).validate_entry_balance(lines):
            return JsonResponse({"msg": "entry_not_balanced", "success": False}, 400)
        
        # بروزرسانی وضعیت
        from datetime import datetime
        JournalEntries(self.request).where({"_id": ObjectId(id)}).update({
            "status": "Submitted",
            "posted_by": self.request.user.get('_id') if hasattr(self.request, 'user') else None,
            "posted_at": datetime.now()
        })
        
        # بروزرسانی مانده حساب‌ها
        self._update_account_balances(ObjectId(id))
        
        return JsonResponse({"msg": "submitted"})

    def _update_account_balances(self, entry_id):
        """بروزرسانی مانده حساب‌ها پس از ثبت سند"""
        lines = JournalEntryLines(self.request).where({"journal_entry": entry_id}).get()
        
        for line in lines:
            account_id = line.get('account')
            debit = Decimal(str(line.get('debit', 0)))
            credit = Decimal(str(line.get('credit', 0)))
            
            # دریافت حساب فعلی
            account = Accounts(self.request).where({"_id": account_id}).first()
            if account:
                new_debit_balance = Decimal(str(account.get('debit_balance', 0))) + debit
                new_credit_balance = Decimal(str(account.get('credit_balance', 0))) + credit
                new_balance = new_debit_balance - new_credit_balance
                
                Accounts(self.request).where({"_id": account_id}).update({
                    "debit_balance": new_debit_balance,
                    "credit_balance": new_credit_balance,
                    "balance": new_balance
                })

    def cancel(self, id):
        """ابطال سند حسابداری"""
        entry = JournalEntries(self.request).where({"_id": ObjectId(id)}).first()
        if not entry:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        
        if entry.get('status') == 'Cancelled':
            return JsonResponse({"msg": "already_cancelled", "success": False}, 400)
        
        JournalEntries(self.request).where({"_id": ObjectId(id)}).update({
            "status": "Cancelled"
        })
        
        return JsonResponse({"msg": "cancelled"})

    def get_by_period(self, fiscal_year_id, period=None):
        """دریافت اسناد یک دوره مالی"""
        entries = JournalEntries(self.request).get_entries_by_period(
            ObjectId(fiscal_year_id), 
            int(period) if period else None
        )
        return JsonResponse(entries)


class CostCenterController:
    """کنترلر مدیریت مراکز هزینه"""
    
    def __init__(self, request: Request) -> None:
        self.request = request

    def __inputs(self, id=None):
        return Validate(self.request.inputs).rules(
            {
                "cost_center_code": [vr.Required, vr.String, vr.MaxLen(50), vr.Unique(CostCenters(self.request), "cost_center_code", id)],
                "cost_center_name": [vr.Required, vr.String, vr.MaxLen(200)],
                "cost_center_name_en": [vr.String, vr.MaxLen(200)],
                "parent_cost_center": [vr.ObjectId],
                "level": [vr.Integer, vr.Min(1), vr.Max(10)],
                "is_group": [vr.Bool],
                "is_active": [vr.Bool],
                "company": [vr.Required, vr.ObjectId],
                "manager": [vr.String],
                "description": [vr.String, vr.MaxLen(500)]
            }
        )

    def index(self):
        """دریافت لیست مراکز هزینه"""
        m = Table(CostCenters(self.request))
        m.fields = {
            "_id": {"type": "r-text-input", "formInput": False},
            "cost_center_code": {"type": "r-text-input", "props": {"rules": ["required"]}},
            "cost_center_name": {"type": "r-text-input", "props": {"rules": ["required"]}},
            "is_active": {"type": "r-switch"},
            "updated_at": {"type": "r-time-ago", "formInput": False},
        }
        m.search_fields = ["cost_center_code", "cost_center_name"]
        return JsonResponse(m.index())

    def store(self):
        """ایجاد مرکز هزینه جدید"""
        data = self.__inputs()
        CostCenters(self.request).create(data)
        return JsonResponse({"msg": "stored"})

    def update(self, id):
        """بروزرسانی مرکز هزینه"""
        data = self.__inputs(id)
        CostCenters(self.request).where({"_id": id}).update(data)
        return JsonResponse({"msg": "updated"})

    def delete(self, id):
        """حذف مرکز هزینه"""
        CostCenters(self.request).where({"_id": id}).delete()
        return JsonResponse({"msg": "deleted"})

    def show(self, id):
        """دریافت جزئیات مرکز هزینه"""
        cost_center = CostCenters(self.request).where({"_id": id}).first()
        if not cost_center:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        return JsonResponse(cost_center)
