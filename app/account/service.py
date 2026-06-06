"""
Accounts Module Service Layer
سرویس‌های بیزنس لجستیک برای حسابداری
"""

from datetime import datetime
from typing import Dict, List, Optional, Tuple

from bson import ObjectId

from app.account.model import (
    Account,
    Accounts,
    CostCenter,
    CostCenters,
    GLEntries,
    GLEntry,
    JournalEntries,
    JournalEntry,
)


class AccountService:
    """سرویس‌های مرتبط با حساب‌ها"""

    def __init__(self, request=None):
        self.request = request

    def create_account(self, data: dict) -> dict:
        """ایجاد حساب جدید"""
        account_model = Accounts(self.request)

        # اعتبار‌سنجی‌های اضافی
        self._validate_account_creation(data)

        # تنظیم زمان‌ها
        data["created_at"] = datetime.now()
        data["updated_at"] = datetime.now()

        return account_model.create(data)

    def update_account(self, account_id: str, data: dict) -> dict:
        """بروزرسانی حساب"""
        account_model = Accounts(self.request)

        # بررسی‌های موجودی
        existing = account_model.where({"_id": ObjectId(account_id)}).first()
        if not existing:
            raise ValueError("حساب یافت نشد")

        # بررسی اینکه آیا حساب منجمد است
        if existing.get("freeze_account"):
            raise ValueError("نمی‌توان حساب منجمد را ویرایش کرد")

        data["updated_at"] = datetime.now()
        return account_model.where({"_id": ObjectId(account_id)}).update(data)

    def get_account_balance(self, account_id: str) -> float:
        """دریافت موجودی حساب"""
        gl_model = GLEntries(self.request)
        entries = gl_model.where({"account": account_id, "docstatus": 1}).get()

        total_debit = sum(float(e.get("debit", 0)) for e in entries)
        total_credit = sum(float(e.get("credit", 0)) for e in entries)

        return total_debit - total_credit

    def get_account_tree(self, company: str) -> List[dict]:
        """دریافت درخت حساب‌ها"""
        account_model = Accounts(self.request)
        accounts = account_model.where({"company": company, "disabled": False}).get()

        return self._build_tree(accounts)

    def validate_account_hierarchy(self, account_id: str) -> bool:
        """اعتبار‌سنجی سلسله‌مراتب حساب"""
        account_model = Accounts(self.request)
        account = account_model.where({"_id": ObjectId(account_id)}).first()

        if not account:
            return False

        # بررسی حلقه‌های دایره‌ای
        current = account
        visited = set()

        while current.get("parent_account"):
            parent_id = current.get("parent_account")

            if parent_id in visited:
                raise ValueError("حلقه در سلسله‌مراتب حساب‌ها شناسایی شد")

            visited.add(parent_id)
            current = account_model.where({"_id": ObjectId(parent_id)}).first()

            if not current:
                break

        return True

    def _validate_account_creation(self, data: dict):
        """اعتبار‌سنجی ایجاد حساب"""
        if not data.get("account_name"):
            raise ValueError("نام حساب الزامی است")

        if not data.get("company"):
            raise ValueError("شرکت الزامی است")

        if data.get("parent_account"):
            self.validate_account_hierarchy(data["parent_account"])

    def _build_tree(self, accounts: List[dict]) -> List[dict]:
        """ساخت درخت از حساب‌ها"""
        root_accounts = [a for a in accounts if not a.get("parent_account")]
        tree = []

        for root in root_accounts:
            tree.append(self._build_node(root, accounts))

        return tree

    def _build_node(self, account: dict, all_accounts: List[dict]) -> dict:
        """ساخت گره درخت"""
        node = {**account, "children": []}

        children = [
            a
            for a in all_accounts
            if a.get("parent_account") == str(account.get("_id"))
        ]

        for child in children:
            node["children"].append(self._build_node(child, all_accounts))

        return node


class CostCenterService:
    """سرویس‌های مرتبط با مراکز هزینه"""

    def __init__(self, request=None):
        self.request = request

    def create_cost_center(self, data: dict) -> dict:
        """ایجاد مرکز هزینه جدید"""
        cc_model = CostCenters(self.request)

        if not data.get("cost_center_name"):
            raise ValueError("نام مرکز هزینه الزامی است")

        if not data.get("company"):
            raise ValueError("شرکت الزامی است")

        data["created_at"] = datetime.now()
        data["updated_at"] = datetime.now()

        return cc_model.create(data)

    def get_cost_center_tree(self, company: str) -> List[dict]:
        """دریافت درخت مراکز هزینه"""
        cc_model = CostCenters(self.request)
        cost_centers = cc_model.where({"company": company, "disabled": False}).get()

        return self._build_tree(cost_centers)

    def _build_tree(self, cost_centers: List[dict]) -> List[dict]:
        """ساخت درخت از مراکز هزینه"""
        root_ccs = [cc for cc in cost_centers if not cc.get("parent_cost_center")]
        tree = []

        for root in root_ccs:
            tree.append(self._build_node(root, cost_centers))

        return tree

    def _build_node(self, cc: dict, all_ccs: List[dict]) -> dict:
        """ساخت گره درخت"""
        node = {**cc, "children": []}

        children = [
            c for c in all_ccs if c.get("parent_cost_center") == str(cc.get("_id"))
        ]

        for child in children:
            node["children"].append(self._build_node(child, all_ccs))

        return node


class JournalEntryService:
    """سرویس‌های مرتبط با دفتر یومیه"""

    def __init__(self, request=None):
        self.request = request

    def create_journal_entry(self, data: dict) -> dict:
        """ایجاد یومیه جدید"""
        je_model = JournalEntries(self.request)

        self._validate_journal_entry(data)

        # محاسبه مجموع‌ها
        data["total_debit"] = sum(e.get("debit", 0) for e in data.get("entries", []))
        data["total_credit"] = sum(e.get("credit", 0) for e in data.get("entries", []))

        # بررسی تعادل
        if abs(data["total_debit"] - data["total_credit"]) > 0.01:
            raise ValueError("دفتر یومیه متوازن نیست")

        data["created_at"] = datetime.now()
        data["updated_at"] = datetime.now()
        data["docstatus"] = 0  # Draft

        return je_model.create(data)

    def submit_journal_entry(self, entry_id: str) -> dict:
        """تایید یومیه"""
        je_model = JournalEntries(self.request)

        entry = je_model.where({"_id": ObjectId(entry_id)}).first()
        if not entry:
            raise ValueError("یومیه یافت نشد")

        if entry.get("docstatus") != 0:
            raise ValueError("فقط یومیه‌های پیش‌نویس را می‌توان تایید کرد")

        # ایجاد GL Entries
        self._create_gl_entries(entry)

        # بروزرسانی یومیه
        update_data = {
            "docstatus": 1,
            "submitted_on": datetime.now().strftime("%Y-%m-%d"),
            "submitted_by": getattr(self.request, "user", None),
        }

        return je_model.where({"_id": ObjectId(entry_id)}).update(update_data)

    def cancel_journal_entry(self, entry_id: str) -> dict:
        """لغو یومیه"""
        je_model = JournalEntries(self.request)
        gl_model = GLEntries(self.request)

        entry = je_model.where({"_id": ObjectId(entry_id)}).first()
        if not entry:
            raise ValueError("یومیه یافت نشد")

        if entry.get("docstatus") == 0:
            raise ValueError("فقط یومیه‌های تایید شده را می‌توان لغو کرد")

        # حذف GL Entries
        gl_model.where({"journal_entry": entry_id, "docstatus": 1}).delete()

        # بروزرسانی یومیه
        update_data = {
            "docstatus": 2,
            "cancelled_on": datetime.now().strftime("%Y-%m-%d"),
        }

        return je_model.where({"_id": ObjectId(entry_id)}).update(update_data)

    def get_journal_entries_by_date_range(
        self, company: str, start_date: str, end_date: str
    ) -> List[dict]:
        """دریافت یومیه‌های بر اساس محدوده تاریخی"""
        je_model = JournalEntries(self.request)

        entries = je_model.where(
            {
                "company": company,
                "posting_date": {"$gte": start_date, "$lte": end_date},
                "docstatus": 1,
            }
        ).get()

        return entries

    def _validate_journal_entry(self, data: dict):
        """اعتبار‌سنجی یومیه"""
        if not data.get("company"):
            raise ValueError("شرکت الزامی است")

        if not data.get("posting_date"):
            raise ValueError("تاریخ ثبت الزامی است")

        if not data.get("entries") or len(data["entries"]) < 2:
            raise ValueError("حداقل دو ورودی الزامی است")

    def _create_gl_entries(self, journal_entry: dict):
        """ایجاد GL Entries از یومیه"""
        gl_model = GLEntries(self.request)

        for entry in journal_entry.get("entries", []):
            gl_data = {
                "journal_entry": str(journal_entry.get("_id")),
                "account": entry.get("account"),
                "company": journal_entry.get("company"),
                "posting_date": journal_entry.get("posting_date"),
                "debit": entry.get("debit", 0),
                "credit": entry.get("credit", 0),
                "cost_center": entry.get("cost_center"),
                "docstatus": 1,
                "created_at": datetime.now(),
            }

            gl_model.create(gl_data)


class GeneralLedgerService:
    """سرویس‌های مرتبط با دفتر کل"""

    def __init__(self, request=None):
        self.request = request

    def get_account_ledger(
        self, account_id: str, start_date: str = None, end_date: str = None
    ) -> List[dict]:
        """دریافت دفتر حساب"""
        gl_model = GLEntries(self.request)

        query = {"account": account_id, "docstatus": 1}

        if start_date and end_date:
            query["posting_date"] = {"$gte": start_date, "$lte": end_date}

        entries = gl_model.where(query).get()
        return self._calculate_running_balance(entries)

    def get_trial_balance(self, company: str, as_on_date: str = None) -> dict:
        """دریافت میزان آزمایشی"""
        gl_model = GLEntries(self.request)
        account_model = Accounts(self.request)

        query = {"company": company, "docstatus": 1}

        if as_on_date:
            query["posting_date"] = {"$lte": as_on_date}

        gl_entries = gl_model.where(query).get()
        accounts = account_model.where({"company": company}).get()

        trial_balance = {}

        for account in accounts:
            acc_id = str(account.get("_id"))
            entries = [e for e in gl_entries if e.get("account") == acc_id]

            total_debit = sum(e.get("debit", 0) for e in entries)
            total_credit = sum(e.get("credit", 0) for e in entries)

            trial_balance[acc_id] = {
                "account_name": account.get("account_name"),
                "debit": total_debit,
                "credit": total_credit,
                "balance": total_debit - total_credit,
            }

        return trial_balance

    def get_balance_sheet_data(self, company: str, as_on_date: str) -> dict:
        """دریافت داده‌های ترازنامه"""
        trial_balance = self.get_trial_balance(company, as_on_date)
        account_model = Accounts(self.request)

        balance_sheet = {
            "assets": {"total": 0, "accounts": []},
            "liabilities": {"total": 0, "accounts": []},
            "equity": {"total": 0, "accounts": []},
        }

        for acc_id, balance_data in trial_balance.items():
            account = account_model.where({"_id": ObjectId(acc_id)}).first()

            if not account:
                continue

            root_type = account.get("root_type", "").lower()
            balance = balance_data["balance"]

            acc_info = {"name": balance_data["account_name"], "amount": abs(balance)}

            if root_type == "asset":
                balance_sheet["assets"]["accounts"].append(acc_info)
                balance_sheet["assets"]["total"] += abs(balance)
            elif root_type in ["liability", "liabilities"]:
                balance_sheet["liabilities"]["accounts"].append(acc_info)
                balance_sheet["liabilities"]["total"] += abs(balance)
            elif root_type == "equity":
                balance_sheet["equity"]["accounts"].append(acc_info)
                balance_sheet["equity"]["total"] += abs(balance)

        return balance_sheet

    def get_profit_loss_statement(
        self, company: str, start_date: str, end_date: str
    ) -> dict:
        """دریافت صورت سود و زیان"""
        gl_model = GLEntries(self.request)
        account_model = Accounts(self.request)

        query = {
            "company": company,
            "posting_date": {"$gte": start_date, "$lte": end_date},
            "docstatus": 1,
        }

        gl_entries = gl_model.where(query).get()
        accounts = account_model.where({"company": company}).get()

        pl_statement = {
            "income": {"total": 0, "accounts": []},
            "expense": {"total": 0, "accounts": []},
            "net_profit": 0,
        }

        for account in accounts:
            root_type = account.get("root_type", "").lower()

            if root_type not in ["income", "expense"]:
                continue

            acc_id = str(account.get("_id"))
            entries = [e for e in gl_entries if e.get("account") == acc_id]

            total = sum(e.get("credit", 0) for e in entries) - sum(
                e.get("debit", 0) for e in entries
            )

            if total == 0:
                continue

            acc_info = {"name": account.get("account_name"), "amount": abs(total)}

            if root_type == "income":
                pl_statement["income"]["accounts"].append(acc_info)
                pl_statement["income"]["total"] += abs(total)
            else:
                pl_statement["expense"]["accounts"].append(acc_info)
                pl_statement["expense"]["total"] += abs(total)

        pl_statement["net_profit"] = (
            pl_statement["income"]["total"] - pl_statement["expense"]["total"]
        )

        return pl_statement

    def _calculate_running_balance(self, entries: List[dict]) -> List[dict]:
        """محاسبه موجودی‌های تراکمی"""
        balance = 0
        result = []

        for entry in entries:
            balance += entry.get("debit", 0) - entry.get("credit", 0)
            result.append({**entry, "running_balance": balance})

        return result
