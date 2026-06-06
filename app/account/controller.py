"""
Accounts Module Controller
کنترل‌کننده‌های حسابداری برای API endpoints
"""

from bson import ObjectId
from renus.core.request import Request
from renus.core.response import JsonResponse
from renus.core.validation.validate import Validate, vr

from app.account.model import (
    Accounts,
    CostCenters,
    GLEntries,
    JournalEntries,
)
from app.account.service import (
    AccountService,
    CostCenterService,
    GeneralLedgerService,
    JournalEntryService,
)
from app.account.utils import (
    JournalEntryUtilities,
    ReportUtilities,
    ValidationUtilities,
)
from app.extension.codenus.table.model import Table


class AccountController:
    """کنترل‌کننده حساب‌ها"""

    def __init__(self, request: Request) -> None:
        self.request = request
        self.service = AccountService(request)

    def __inputs(self, id=None):
        """اعتبار‌سنجی داده‌های ورودی"""
        return Validate(self.request.inputs).rules(
            {
                "account_name": [vr.Required, vr.String, vr.MaxLen(120)],
                "account_number": [vr.String, vr.MaxLen(50)],
                "account_type": [vr.String, vr.MaxLen(50)],
                "root_type": [vr.String, vr.MaxLen(50)],
                "is_group": [vr.Bool],
                "parent_account": [vr.String, vr.MaxLen(50)],
                "company": [vr.Required, vr.String, vr.MaxLen(50)],
                "account_currency": [vr.String, vr.MaxLen(10)],
                "freeze_account": [vr.Bool],
                "disabled": [vr.Bool],
                "description": [vr.String, vr.MaxLen(500)],
                "opening_balance": [vr.Float],
            }
        )

    def index(self):
        """دریافت لیست حساب‌ها"""
        m = Table(Accounts(self.request))
        m.fields = {
            "_id": {"type": "r-text-input", "formInput": False},
            "account_name": {
                "type": "r-text-input",
                "props": {"rules": ["required", "max_len:120"]},
            },
            "account_number": {
                "type": "r-text-input",
                "props": {"rules": ["max_len:50"]},
            },
            "root_type": {
                "type": "r-select",
                "props": {
                    "options": ["Asset", "Liability", "Income", "Expense", "Equity"]
                },
            },
            "company": {"type": "r-text-input", "props": {"rules": ["required"]}},
            "freeze_account": {"type": "r-switch"},
            "disabled": {"type": "r-switch"},
            "updated_at": {
                "type": "r-time-ago",
                "formInput": False,
                "label": "آخرین تحدیث",
            },
        }
        m.search_fields = ["account_name", "account_number", "company"]
        return JsonResponse(m.index())

    def store(self):
        """ایجاد حساب جدید"""
        try:
            data = self.__inputs()
            account = self.service.create_account(data)
            return JsonResponse({"msg": "stored", "id": str(account.get("_id"))})
        except ValueError as e:
            return JsonResponse({"msg": str(e), "success": False}, 400)

    def update(self, id):
        """بروزرسانی حساب"""
        try:
            data = self.__inputs(id)
            self.service.update_account(id, data)
            return JsonResponse({"msg": "updated"})
        except ValueError as e:
            return JsonResponse({"msg": str(e), "success": False}, 400)

    def show(self, id):
        """دریافت جزئیات حساب"""
        account = Accounts(self.request).where({"_id": ObjectId(id)}).first()
        if not account:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        return JsonResponse(account)

    def delete(self, id):
        """حذف حساب"""
        Accounts(self.request).where({"_id": ObjectId(id)}).delete()
        return JsonResponse({"msg": "deleted"})

    def get_account_tree(self):
        """دریافت درخت حساب‌ها"""
        company = self.request.get("company")
        if not company:
            return JsonResponse({"msg": "شرکت الزامی است", "success": False}, 400)

        tree = self.service.get_account_tree(company)
        return JsonResponse(tree)

    def get_account_balance(self, id):
        """دریافت موجودی حساب"""
        balance = self.service.get_account_balance(id)
        return JsonResponse({"balance": balance})


class CostCenterController:
    """کنترل‌کننده مراکز هزینه"""

    def __init__(self, request: Request) -> None:
        self.request = request
        self.service = CostCenterService(request)

    def __inputs(self, id=None):
        """اعتبار‌سنجی داده‌های ورودی"""
        return Validate(self.request.inputs).rules(
            {
                "cost_center_name": [vr.Required, vr.String, vr.MaxLen(120)],
                "cost_center_code": [vr.String, vr.MaxLen(50)],
                "is_group": [vr.Bool],
                "parent_cost_center": [vr.String, vr.MaxLen(50)],
                "company": [vr.Required, vr.String, vr.MaxLen(50)],
                "disabled": [vr.Bool],
                "description": [vr.String, vr.MaxLen(500)],
            }
        )

    def index(self):
        """دریافت لیست مراکز هزینه"""
        m = Table(CostCenters(self.request))
        m.fields = {
            "_id": {"type": "r-text-input", "formInput": False},
            "cost_center_name": {
                "type": "r-text-input",
                "props": {"rules": ["required", "max_len:120"]},
            },
            "cost_center_code": {
                "type": "r-text-input",
                "props": {"rules": ["max_len:50"]},
            },
            "company": {"type": "r-text-input", "props": {"rules": ["required"]}},
            "is_group": {"type": "r-switch"},
            "disabled": {"type": "r-switch"},
            "updated_at": {
                "type": "r-time-ago",
                "formInput": False,
                "label": "آخرین تحدیث",
            },
        }
        m.search_fields = ["cost_center_name", "cost_center_code", "company"]
        return JsonResponse(m.index())

    def store(self):
        """ایجاد مرکز هزینه جدید"""
        try:
            data = self.__inputs()
            cc = self.service.create_cost_center(data)
            return JsonResponse({"msg": "stored", "id": str(cc.get("_id"))})
        except ValueError as e:
            return JsonResponse({"msg": str(e), "success": False}, 400)

    def update(self, id):
        """بروزرسانی مرکز هزینه"""
        try:
            data = self.__inputs(id)
            CostCenters(self.request).where({"_id": ObjectId(id)}).update(data)
            return JsonResponse({"msg": "updated"})
        except ValueError as e:
            return JsonResponse({"msg": str(e), "success": False}, 400)

    def show(self, id):
        """دریافت جزئیات مرکز هزینه"""
        cc = CostCenters(self.request).where({"_id": ObjectId(id)}).first()
        if not cc:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        return JsonResponse(cc)

    def delete(self, id):
        """حذف مرکز هزینه"""
        CostCenters(self.request).where({"_id": ObjectId(id)}).delete()
        return JsonResponse({"msg": "deleted"})

    def get_cost_center_tree(self):
        """دریافت درخت مراکز هزینه"""
        company = self.request.get("company")
        if not company:
            return JsonResponse({"msg": "شرکت الزامی است", "success": False}, 400)

        tree = self.service.get_cost_center_tree(company)
        return JsonResponse(tree)


class JournalEntryController:
    """کنترل‌کننده دفتر یومیه"""

    def __init__(self, request: Request) -> None:
        self.request = request
        self.service = JournalEntryService(request)

    def __inputs(self, id=None):
        """اعتبار‌سنجی داده‌های ورودی"""
        return Validate(self.request.inputs).rules(
            {
                "company": [vr.Required, vr.String, vr.MaxLen(50)],
                "posting_date": [vr.Required, vr.String],
                "user_remark": [vr.String, vr.MaxLen(500)],
                "entries": [vr.Required],
            }
        )

    def index(self):
        """دریافت لیست یومیه‌ها"""
        m = Table(JournalEntries(self.request))
        m.fields = {
            "_id": {"type": "r-text-input", "formInput": False},
            "company": {"type": "r-text-input", "props": {"rules": ["required"]}},
            "posting_date": {
                "type": "r-date-input",
                "props": {"rules": ["required"]},
            },
            "total_debit": {"type": "r-number-input", "formInput": False},
            "total_credit": {"type": "r-number-input", "formInput": False},
            "docstatus": {
                "type": "r-select",
                "formInput": False,
                "props": {"options": ["پیش‌نویس", "تایید شده", "لغو شده"]},
            },
            "updated_at": {
                "type": "r-time-ago",
                "formInput": False,
                "label": "آخرین تحدیث",
            },
        }
        m.search_fields = ["company", "posting_date"]
        return JsonResponse(m.index())

    def store(self):
        """ایجاد یومیه جدید"""
        try:
            data = self.__inputs()

            # اعتبار‌سنجی ورودی‌های یومیه
            is_valid, error_msg = JournalEntryUtilities.validate_journal_entry_entries(
                data.get("entries", [])
            )
            if not is_valid:
                return JsonResponse({"msg": error_msg, "success": False}, 400)

            je = self.service.create_journal_entry(data)
            return JsonResponse({"msg": "stored", "id": str(je.get("_id"))})
        except ValueError as e:
            return JsonResponse({"msg": str(e), "success": False}, 400)

    def update(self, id):
        """بروزرسانی یومیه (فقط پیش‌نویس‌ها)"""
        try:
            je = JournalEntries(self.request).where({"_id": ObjectId(id)}).first()
            if not je:
                return JsonResponse({"msg": "not_found", "success": False}, 404)

            if je.get("docstatus") != 0:
                return JsonResponse(
                    {
                        "msg": "فقط یومیه‌های پیش‌نویس را می‌توان ویرایش کرد",
                        "success": False,
                    },
                    400,
                )

            data = self.__inputs(id)
            JournalEntries(self.request).where({"_id": ObjectId(id)}).update(data)
            return JsonResponse({"msg": "updated"})
        except ValueError as e:
            return JsonResponse({"msg": str(e), "success": False}, 400)

    def show(self, id):
        """دریافت جزئیات یومیه"""
        je = JournalEntries(self.request).where({"_id": ObjectId(id)}).first()
        if not je:
            return JsonResponse({"msg": "not_found", "success": False}, 404)

        je["summary"] = JournalEntryUtilities.format_journal_entry_summary(je)
        return JsonResponse(je)

    def delete(self, id):
        """حذف یومیه (فقط پیش‌نویس‌ها)"""
        je = JournalEntries(self.request).where({"_id": ObjectId(id)}).first()
        if not je:
            return JsonResponse({"msg": "not_found", "success": False}, 404)

        if je.get("docstatus") != 0:
            return JsonResponse(
                {"msg": "فقط یومیه‌های پیش‌نویس را می‌توان حذف کرد", "success": False},
                400,
            )

        JournalEntries(self.request).where({"_id": ObjectId(id)}).delete()
        return JsonResponse({"msg": "deleted"})

    def submit(self, id):
        """تایید یومیه"""
        try:
            self.service.submit_journal_entry(id)
            return JsonResponse({"msg": "یومیه تایید شد"})
        except ValueError as e:
            return JsonResponse({"msg": str(e), "success": False}, 400)

    def cancel(self, id):
        """لغو یومیه"""
        try:
            self.service.cancel_journal_entry(id)
            return JsonResponse({"msg": "یومیه لغو شد"})
        except ValueError as e:
            return JsonResponse({"msg": str(e), "success": False}, 400)

    def get_by_date_range(self):
        """دریافت یومیه‌های در یک محدوده تاریخی"""
        company = self.request.get("company")
        start_date = self.request.get("start_date")
        end_date = self.request.get("end_date")

        if not all([company, start_date, end_date]):
            return JsonResponse(
                {
                    "msg": "شرکت، تاریخ شروع و تاریخ پایان الزامی هستند",
                    "success": False,
                },
                400,
            )

        entries = self.service.get_journal_entries_by_date_range(
            company, start_date, end_date
        )
        return JsonResponse(entries)


class GLEntryController:
    """کنترل‌کننده دفتر کل"""

    def __init__(self, request: Request) -> None:
        self.request = request
        self.service = GeneralLedgerService(request)

    def get_account_ledger(self):
        """دریافت دفتر حساب"""
        account_id = self.request.get("account_id")
        start_date = self.request.get("start_date")
        end_date = self.request.get("end_date")

        if not account_id:
            return JsonResponse({"msg": "آیدی حساب الزامی است", "success": False}, 400)

        ledger = self.service.get_account_ledger(account_id, start_date, end_date)
        return JsonResponse(ledger)

    def get_trial_balance(self):
        """دریافت میزان آزمایشی"""
        company = self.request.get("company")
        as_on_date = self.request.get("as_on_date")

        if not company:
            return JsonResponse({"msg": "شرکت الزامی است", "success": False}, 400)

        trial_balance = self.service.get_trial_balance(company, as_on_date)
        formatted = ReportUtilities.format_trial_balance(trial_balance)
        return JsonResponse(formatted)

    def get_balance_sheet(self):
        """دریافت ترازنامه"""
        company = self.request.get("company")
        as_on_date = self.request.get("as_on_date")

        if not company or not as_on_date:
            return JsonResponse(
                {"msg": "شرکت و تاریخ الزامی هستند", "success": False}, 400
            )

        balance_sheet = self.service.get_balance_sheet_data(company, as_on_date)
        formatted = ReportUtilities.format_balance_sheet(balance_sheet)
        return JsonResponse(formatted)

    def get_profit_loss(self):
        """دریافت صورت سود و زیان"""
        company = self.request.get("company")
        start_date = self.request.get("start_date")
        end_date = self.request.get("end_date")

        if not all([company, start_date, end_date]):
            return JsonResponse(
                {
                    "msg": "شرکت، تاریخ شروع و تاریخ پایان الزامی هستند",
                    "success": False,
                },
                400,
            )

        pl_statement = self.service.get_profit_loss_statement(
            company, start_date, end_date
        )
        formatted = ReportUtilities.format_profit_loss_statement(pl_statement)
        return JsonResponse(formatted)
