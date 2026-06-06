"""
Accounts Module Utilities
توابع کمکی برای ماژول حسابداری
"""

from datetime import datetime
from typing import Dict, List, Optional, Tuple

from bson import ObjectId


class AccountUtilities:
    """توابع کمکی برای حساب‌ها"""

    @staticmethod
    def format_currency(
        amount: float, currency: str = "USD", decimal_places: int = 2
    ) -> str:
        """فرمت‌کردن مقدار واحد پول

        Args:
            amount: مقدار
            currency: نوع واحد پول
            decimal_places: تعداد اعشار

        Returns:
            str: مقدار فرمت‌شده
        """
        currency_symbols = {
            "USD": "$",
            "EUR": "€",
            "GBP": "£",
            "JPY": "¥",
            "INR": "₹",
            "IRR": "﷼",
            "SAR": "﷼",
            "AED": "د.إ",
            "CNY": "¥",
            "CAD": "$",
            "AUD": "$",
        }

        symbol = currency_symbols.get(currency, currency)
        return f"{symbol} {amount:,.{decimal_places}f}"

    @staticmethod
    def is_debit_account(root_type: str) -> bool:
        """بررسی اینکه آیا حساب نوع بدهکار است

        Args:
            root_type: نوع ریشه حساب

        Returns:
            bool: آیا بدهکار است
        """
        debit_accounts = ["asset", "expense"]
        return root_type.lower() in debit_accounts

    @staticmethod
    def is_credit_account(root_type: str) -> bool:
        """بررسی اینکه آیا حساب نوع بستانکار است

        Args:
            root_type: نوع ریشه حساب

        Returns:
            bool: آیا بستانکار است
        """
        credit_accounts = ["liability", "income", "equity"]
        return root_type.lower() in credit_accounts

    @staticmethod
    def get_account_group_name(root_type: str) -> str:
        """دریافت نام گروه حساب

        Args:
            root_type: نوع ریشه حساب

        Returns:
            str: نام گروه
        """
        groups = {
            "asset": "دارایی‌ها",
            "liability": "بدهی‌ها",
            "income": "درآمدها",
            "expense": "هزینه‌ها",
            "equity": "سرمایه",
        }
        return groups.get(root_type.lower(), root_type)

    @staticmethod
    def validate_debit_credit_balance(
        total_debit: float, total_credit: float, tolerance: float = 0.01
    ) -> bool:
        """اعتبار‌سنجی تعادل بدهکار و بستانکار

        Args:
            total_debit: مجموع بدهکار
            total_credit: مجموع بستانکار
            tolerance: حد مجاز تفاوت

        Returns:
            bool: آیا متوازن است
        """
        return abs(total_debit - total_credit) <= tolerance


class CostCenterUtilities:
    """توابع کمکی برای مراکز هزینه"""

    @staticmethod
    def get_cost_center_hierarchy_level(cc_tree: dict, cc_id: str) -> int:
        """دریافت سطح سلسله‌مراتب مرکز هزینه

        Args:
            cc_tree: درخت مراکز هزینه
            cc_id: آیدی مرکز هزینه

        Returns:
            int: سطح
        """

        def find_level(node, target_id, level=1):
            if str(node.get("_id")) == target_id:
                return level

            for child in node.get("children", []):
                result = find_level(child, target_id, level + 1)
                if result is not None:
                    return result

            return None

        if isinstance(cc_tree, list):
            for root in cc_tree:
                level = find_level(root, cc_id)
                if level is not None:
                    return level
        else:
            return find_level(cc_tree, cc_id)

        return 0

    @staticmethod
    def get_all_child_cost_centers(cc_id: str, all_ccs: List[dict]) -> List[str]:
        """دریافت تمام مراکز هزینه فرزند

        Args:
            cc_id: آیدی مرکز هزینه
            all_ccs: لیست تمام مراکز هزینه

        Returns:
            List[str]: لیست آیدی‌های مراکز هزینه فرزند
        """
        children = []

        def add_children(parent_id):
            for cc in all_ccs:
                if str(cc.get("parent_cost_center")) == parent_id:
                    children.append(str(cc.get("_id")))
                    add_children(str(cc.get("_id")))

        add_children(cc_id)
        return children


class JournalEntryUtilities:
    """توابع کمکی برای دفتر یومیه"""

    @staticmethod
    def get_docstatus_label(docstatus: int) -> str:
        """دریافت برچسب وضعیت سند

        Args:
            docstatus: وضعیت سند (0=Draft, 1=Submitted, 2=Cancelled)

        Returns:
            str: برچسب
        """
        labels = {0: "پیش‌نویس", 1: "تایید شده", 2: "لغو شده"}
        return labels.get(docstatus, "نامشخص")

    @staticmethod
    def get_docstatus_color(docstatus: int) -> str:
        """دریافت رنگ وضعیت سند

        Args:
            docstatus: وضعیت سند

        Returns:
            str: رنگ (Hex)
        """
        colors = {
            0: "#FFC107",  # Amber - Draft
            1: "#4CAF50",  # Green - Submitted
            2: "#F44336",  # Red - Cancelled
        }
        return colors.get(docstatus, "#9E9E9E")

    @staticmethod
    def format_journal_entry_summary(je: dict) -> dict:
        """فرمت‌کردن خلاصه یومیه

        Args:
            je: داده‌های یومیه

        Returns:
            dict: خلاصه فرمت‌شده
        """
        return {
            "id": str(je.get("_id")),
            "company": je.get("company"),
            "posting_date": je.get("posting_date"),
            "status": JournalEntryUtilities.get_docstatus_label(je.get("docstatus", 0)),
            "total_debit": je.get("total_debit", 0),
            "total_credit": je.get("total_credit", 0),
            "entry_count": len(je.get("entries", [])),
            "user_remark": je.get("user_remark", ""),
        }

    @staticmethod
    def validate_journal_entry_entries(
        entries: List[dict],
    ) -> Tuple[bool, Optional[str]]:
        """اعتبار‌سنجی ورودی‌های یومیه

        Args:
            entries: لیست ورودی‌ها

        Returns:
            Tuple[bool, Optional[str]]: (معتبر است، پیام خطا)
        """
        if not entries or len(entries) < 2:
            return False, "حداقل دو ورودی الزامی است"

        total_debit = sum(e.get("debit", 0) for e in entries)
        total_credit = sum(e.get("credit", 0) for e in entries)

        if abs(total_debit - total_credit) > 0.01:
            return (
                False,
                f"یومیه متوازن نیست (بدهکار: {total_debit}, بستانکار: {total_credit})",
            )

        for i, entry in enumerate(entries):
            if not entry.get("account"):
                return False, f"ورودی {i + 1}: حساب الزامی است"

            if entry.get("debit", 0) < 0 or entry.get("credit", 0) < 0:
                return False, f"ورودی {i + 1}: مقادیر نباید منفی باشند"

            if entry.get("debit", 0) > 0 and entry.get("credit", 0) > 0:
                return False, f"ورودی {i + 1}: یک ورودی نمی‌تواند بدهکار و بستانکار باشد"

        return True, None


class ReportUtilities:
    """توابع کمکی برای گزارش‌ها"""

    @staticmethod
    def format_trial_balance(trial_balance: dict) -> List[dict]:
        """فرمت‌کردن میزان آزمایشی

        Args:
            trial_balance: داده‌های میزان آزمایشی

        Returns:
            List[dict]: میزان آزمایشی فرمت‌شده
        """
        formatted = []
        total_debit = 0
        total_credit = 0

        for acc_id, balance_data in trial_balance.items():
            debit = balance_data.get("debit", 0)
            credit = balance_data.get("credit", 0)

            total_debit += debit
            total_credit += credit

            formatted.append(
                {
                    "account": balance_data.get("account_name"),
                    "debit": debit,
                    "credit": credit,
                    "balance": balance_data.get("balance", 0),
                }
            )

        formatted.sort(key=lambda x: x["account"])

        formatted.append(
            {
                "account": "مجموع",
                "debit": total_debit,
                "credit": total_credit,
                "balance": total_debit - total_credit,
                "is_total": True,
            }
        )

        return formatted

    @staticmethod
    def format_balance_sheet(balance_sheet: dict) -> dict:
        """فرمت‌کردن ترازنامه

        Args:
            balance_sheet: داده‌های ترازنامه

        Returns:
            dict: ترازنامه فرمت‌شده
        """
        total_assets = balance_sheet["assets"]["total"]
        total_liabilities = balance_sheet["liabilities"]["total"]
        total_equity = balance_sheet["equity"]["total"]

        return {
            "assets": {
                "label": "دارایی‌ها",
                "total": total_assets,
                "accounts": balance_sheet["assets"]["accounts"],
            },
            "liabilities": {
                "label": "بدهی‌ها",
                "total": total_liabilities,
                "accounts": balance_sheet["liabilities"]["accounts"],
            },
            "equity": {
                "label": "سرمایه",
                "total": total_equity,
                "accounts": balance_sheet["equity"]["accounts"],
            },
            "total_liabilities_and_equity": total_liabilities + total_equity,
            "is_balanced": abs(total_assets - (total_liabilities + total_equity))
            < 0.01,
        }

    @staticmethod
    def format_profit_loss_statement(pl_statement: dict) -> dict:
        """فرمت‌کردن صورت سود و زیان

        Args:
            pl_statement: داده‌های صورت سود و زیان

        Returns:
            dict: صورت سود و زیان فرمت‌شده
        """
        return {
            "income": {
                "label": "درآمدها",
                "total": pl_statement["income"]["total"],
                "accounts": pl_statement["income"]["accounts"],
            },
            "expense": {
                "label": "هزینه‌ها",
                "total": pl_statement["expense"]["total"],
                "accounts": pl_statement["expense"]["accounts"],
            },
            "net_profit": pl_statement["net_profit"],
            "gross_margin": (
                pl_statement["income"]["total"] - pl_statement["expense"]["total"]
            )
            / max(pl_statement["income"]["total"], 1)
            * 100,
        }


class ValidationUtilities:
    """توابع اعتبار‌سنجی برای حسابداری"""

    @staticmethod
    def validate_account_name(account_name: str) -> Tuple[bool, Optional[str]]:
        """اعتبار‌سنجی نام حساب

        Args:
            account_name: نام حساب

        Returns:
            Tuple[bool, Optional[str]]: (معتبر است، پیام خطا)
        """
        if not account_name or len(account_name.strip()) == 0:
            return False, "نام حساب نمی‌تواند خالی باشد"

        if len(account_name) > 120:
            return False, "نام حساب نمی‌تواند بیش از 120 کاراکتر باشد"

        return True, None

    @staticmethod
    def validate_posting_date(posting_date: str) -> Tuple[bool, Optional[str]]:
        """اعتبار‌سنجی تاریخ ثبت

        Args:
            posting_date: تاریخ ثبت (YYYY-MM-DD)

        Returns:
            Tuple[bool, Optional[str]]: (معتبر است، پیام خطا)
        """
        try:
            datetime.strptime(posting_date, "%Y-%m-%d")
            return True, None
        except ValueError:
            return False, "فرمت تاریخ نامعتبر است (الگو: YYYY-MM-DD)"

    @staticmethod
    def validate_amount(
        amount: float, allow_negative: bool = False
    ) -> Tuple[bool, Optional[str]]:
        """اعتبار‌سنجی مقدار

        Args:
            amount: مقدار
            allow_negative: آیا مقادیر منفی مجاز است

        Returns:
            Tuple[bool, Optional[str]]: (معتبر است، پیام خطا)
        """
        try:
            amount = float(amount)

            if not allow_negative and amount < 0:
                return False, "مقدار نمی‌تواند منفی باشد"

            if amount > 999999999.99:
                return False, "مقدار بسیار بزرگ است"

            return True, None
        except (ValueError, TypeError):
            return False, "مقدار معتبر نیست"

    @staticmethod
    def validate_currency_code(currency_code: str) -> Tuple[bool, Optional[str]]:
        """اعتبار‌سنجی کد واحد پول

        Args:
            currency_code: کد واحد پول (ISO 4217)

        Returns:
            Tuple[bool, Optional[str]]: (معتبر است، پیام خطا)
        """
        valid_currencies = {
            "USD",
            "EUR",
            "GBP",
            "JPY",
            "CHF",
            "CAD",
            "AUD",
            "NZD",
            "CNY",
            "INR",
            "IRR",
            "SAR",
            "AED",
            "QAR",
            "KWD",
            "BHD",
            "OMR",
            "JOD",
            "IQD",
            "LBP",
            "EGP",
            "TND",
            "DZD",
            "MAD",
            "ZAR",
            "NGN",
            "KES",
            "MXN",
            "BRL",
            "RUB",
            "TRY",
            "SEK",
            "NOK",
            "DKK",
            "CZK",
            "PLN",
        }

        if currency_code.upper() not in valid_currencies:
            return False, "کد واحد پول نامعتبر است"

        return True, None


# توابع کمکی سطح بالا
def format_currency_amount(amount: float, currency: str = "USD") -> str:
    """Shorthand برای format_currency"""
    return AccountUtilities.format_currency(amount, currency)


def is_debit_account_type(root_type: str) -> bool:
    """Shorthand برای is_debit_account"""
    return AccountUtilities.is_debit_account(root_type)


def is_credit_account_type(root_type: str) -> bool:
    """Shorthand برای is_credit_account"""
    return AccountUtilities.is_credit_account(root_type)


def validate_debit_credit(total_debit: float, total_credit: float) -> bool:
    """Shorthand برای validate_debit_credit_balance"""
    return AccountUtilities.validate_debit_credit_balance(total_debit, total_credit)
