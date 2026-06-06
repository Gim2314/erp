"""
Accounts Module Tests
تست‌های ماژول حسابداری
"""

import unittest
from datetime import datetime
from unittest.mock import MagicMock, patch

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
from app.account.service import (
    AccountService,
    CostCenterService,
    GeneralLedgerService,
    JournalEntryService,
)
from app.account.utils import (
    AccountUtilities,
    JournalEntryUtilities,
    ReportUtilities,
    ValidationUtilities,
)


class TestAccountService(unittest.TestCase):
    """تست‌های AccountService"""

    def setUp(self):
        """تنظیمات پیش‌آزمایش"""
        self.mock_request = MagicMock()
        self.service = AccountService(self.mock_request)

    def test_is_debit_account(self):
        """تست شناسایی حساب بدهکار"""
        self.assertTrue(AccountUtilities.is_debit_account("asset"))
        self.assertTrue(AccountUtilities.is_debit_account("expense"))
        self.assertFalse(AccountUtilities.is_debit_account("liability"))
        self.assertFalse(AccountUtilities.is_debit_account("income"))

    def test_is_credit_account(self):
        """تست شناسایی حساب بستانکار"""
        self.assertTrue(AccountUtilities.is_credit_account("liability"))
        self.assertTrue(AccountUtilities.is_credit_account("income"))
        self.assertTrue(AccountUtilities.is_credit_account("equity"))
        self.assertFalse(AccountUtilities.is_credit_account("asset"))

    def test_format_currency(self):
        """تست فرمت‌کردن مقدار واحد پول"""
        result = AccountUtilities.format_currency(1000.50, "USD")
        self.assertIn("$", result)
        self.assertIn("1,000.50", result)

    def test_validate_account_name(self):
        """تست اعتبار‌سنجی نام حساب"""
        is_valid, msg = ValidationUtilities.validate_account_name("حساب جاری")
        self.assertTrue(is_valid)

        is_valid, msg = ValidationUtilities.validate_account_name("")
        self.assertFalse(is_valid)

    def test_validate_posting_date(self):
        """تست اعتبار‌سنجی تاریخ ثبت"""
        is_valid, msg = ValidationUtilities.validate_posting_date("2024-01-15")
        self.assertTrue(is_valid)

        is_valid, msg = ValidationUtilities.validate_posting_date("15/01/2024")
        self.assertFalse(is_valid)

    def test_validate_amount(self):
        """تست اعتبار‌سنجی مقدار"""
        is_valid, msg = ValidationUtilities.validate_amount(100.50)
        self.assertTrue(is_valid)

        is_valid, msg = ValidationUtilities.validate_amount(-50)
        self.assertFalse(is_valid)

        is_valid, msg = ValidationUtilities.validate_amount(-50, allow_negative=True)
        self.assertTrue(is_valid)

    def test_validate_currency_code(self):
        """تست اعتبار‌سنجی کد واحد پول"""
        is_valid, msg = ValidationUtilities.validate_currency_code("USD")
        self.assertTrue(is_valid)

        is_valid, msg = ValidationUtilities.validate_currency_code("XYZ")
        self.assertFalse(is_valid)


class TestJournalEntryService(unittest.TestCase):
    """تست‌های JournalEntryService"""

    def setUp(self):
        """تنظیمات پیش‌آزمایش"""
        self.mock_request = MagicMock()
        self.service = JournalEntryService(self.mock_request)

    def test_validate_journal_entry_entries(self):
        """تست اعتبار‌سنجی ورودی‌های یومیه"""
        # یومیه معتبر
        entries = [
            {"account": "acc1", "debit": 100, "credit": 0},
            {"account": "acc2", "debit": 0, "credit": 100},
        ]
        is_valid, msg = JournalEntryUtilities.validate_journal_entry_entries(entries)
        self.assertTrue(is_valid)

        # یومیه نامتوازن
        entries = [
            {"account": "acc1", "debit": 100, "credit": 0},
            {"account": "acc2", "debit": 0, "credit": 50},
        ]
        is_valid, msg = JournalEntryUtilities.validate_journal_entry_entries(entries)
        self.assertFalse(is_valid)

        # کمتر از دو ورودی
        entries = [{"account": "acc1", "debit": 100, "credit": 0}]
        is_valid, msg = JournalEntryUtilities.validate_journal_entry_entries(entries)
        self.assertFalse(is_valid)

    def test_get_docstatus_label(self):
        """تست دریافت برچسب وضعیت سند"""
        self.assertEqual(JournalEntryUtilities.get_docstatus_label(0), "پیش‌نویس")
        self.assertEqual(JournalEntryUtilities.get_docstatus_label(1), "تایید شده")
        self.assertEqual(JournalEntryUtilities.get_docstatus_label(2), "لغو شده")

    def test_format_journal_entry_summary(self):
        """تست فرمت‌کردن خلاصه یومیه"""
        je = {
            "_id": ObjectId(),
            "company": "ABC",
            "posting_date": "2024-01-15",
            "docstatus": 1,
            "total_debit": 1000,
            "total_credit": 1000,
            "entries": [{}, {}],
            "user_remark": "یادداشت",
        }
        summary = JournalEntryUtilities.format_journal_entry_summary(je)
        self.assertEqual(summary["company"], "ABC")
        self.assertEqual(summary["status"], "تایید شده")
        self.assertEqual(summary["entry_count"], 2)


class TestReportUtilities(unittest.TestCase):
    """تست‌های ReportUtilities"""

    def test_format_trial_balance(self):
        """تست فرمت‌کردن میزان آزمایشی"""
        trial_balance = {
            "acc1": {
                "account_name": "حساب جاری",
                "debit": 1000,
                "credit": 0,
                "balance": 1000,
            },
            "acc2": {
                "account_name": "درآمد فروش",
                "debit": 0,
                "credit": 500,
                "balance": -500,
            },
        }
        formatted = ReportUtilities.format_trial_balance(trial_balance)

        # بررسی وجود ردیف مجموع
        total_row = [r for r in formatted if r.get("is_total")]
        self.assertEqual(len(total_row), 1)
        self.assertEqual(total_row[0]["debit"], 1000)
        self.assertEqual(total_row[0]["credit"], 500)

    def test_format_balance_sheet(self):
        """تست فرمت‌کردن ترازنامه"""
        balance_sheet = {
            "assets": {"total": 10000, "accounts": []},
            "liabilities": {"total": 6000, "accounts": []},
            "equity": {"total": 4000, "accounts": []},
        }
        formatted = ReportUtilities.format_balance_sheet(balance_sheet)

        self.assertEqual(formatted["assets"]["total"], 10000)
        self.assertEqual(formatted["total_liabilities_and_equity"], 10000)
        self.assertTrue(formatted["is_balanced"])

    def test_validate_debit_credit_balance(self):
        """تست اعتبار‌سنجی تعادل بدهکار و بستانکار"""
        # متوازن
        is_balanced = AccountUtilities.validate_debit_credit_balance(1000, 1000)
        self.assertTrue(is_balanced)

        # نامتوازن بیش از حد مجاز
        is_balanced = AccountUtilities.validate_debit_credit_balance(1000, 900)
        self.assertFalse(is_balanced)

        # تفاوت کوچک قابل قبول
        is_balanced = AccountUtilities.validate_debit_credit_balance(1000, 1000.005)
        self.assertTrue(is_balanced)


class TestGeneralLedgerService(unittest.TestCase):
    """تست‌های GeneralLedgerService"""

    def setUp(self):
        """تنظیمات پیش‌آزمایش"""
        self.mock_request = MagicMock()
        self.service = GeneralLedgerService(self.mock_request)

    def test_calculate_running_balance(self):
        """تست محاسبه موجودی‌های تراکمی"""
        entries = [
            {"debit": 100, "credit": 0},
            {"debit": 0, "credit": 50},
            {"debit": 200, "credit": 0},
        ]

        result = self.service._calculate_running_balance(entries)

        self.assertEqual(result[0]["running_balance"], 100)
        self.assertEqual(result[1]["running_balance"], 50)
        self.assertEqual(result[2]["running_balance"], 250)


class TestCostCenterService(unittest.TestCase):
    """تست‌های CostCenterService"""

    def setUp(self):
        """تنظیمات پیش‌آزمایش"""
        self.mock_request = MagicMock()
        self.service = CostCenterService(self.mock_request)

    def test_get_all_child_cost_centers(self):
        """تست دریافت تمام مراکز هزینه فرزند"""
        from app.account.utils import CostCenterUtilities

        all_ccs = [
            {"_id": ObjectId("111111111111111111111111"), "parent_cost_center": None},
            {
                "_id": ObjectId("222222222222222222222222"),
                "parent_cost_center": "111111111111111111111111",
            },
            {
                "_id": ObjectId("333333333333333333333333"),
                "parent_cost_center": "111111111111111111111111",
            },
            {
                "_id": ObjectId("444444444444444444444444"),
                "parent_cost_center": "222222222222222222222222",
            },
        ]

        children = CostCenterUtilities.get_all_child_cost_centers(
            "111111111111111111111111", all_ccs
        )

        self.assertEqual(len(children), 3)


class TestAccountUtilities(unittest.TestCase):
    """تست‌های AccountUtilities"""

    def test_get_account_group_name(self):
        """تست دریافت نام گروه حساب"""
        self.assertEqual(AccountUtilities.get_account_group_name("asset"), "دارایی‌ها")
        self.assertEqual(AccountUtilities.get_account_group_name("liability"), "بدهی‌ها")
        self.assertEqual(AccountUtilities.get_account_group_name("income"), "درآمدها")
        self.assertEqual(AccountUtilities.get_account_group_name("expense"), "هزینه‌ها")
        self.assertEqual(AccountUtilities.get_account_group_name("equity"), "سرمایه")


class TestValidationUtilities(unittest.TestCase):
    """تست‌های ValidationUtilities"""

    def test_validate_account_name_edge_cases(self):
        """تست حالات حاشیه‌ای برای نام حساب"""
        # نام طولانی
        long_name = "ن" * 121
        is_valid, msg = ValidationUtilities.validate_account_name(long_name)
        self.assertFalse(is_valid)

        # نام خالی
        is_valid, msg = ValidationUtilities.validate_account_name("   ")
        self.assertFalse(is_valid)

        # نام معتبر
        is_valid, msg = ValidationUtilities.validate_account_name("حساب جاری - بانک")
        self.assertTrue(is_valid)

    def test_validate_amount_edge_cases(self):
        """تست حالات حاشیه‌ای برای مقدار"""
        # مقدار بسیار بزرگ
        is_valid, msg = ValidationUtilities.validate_amount(999999999.99)
        self.assertTrue(is_valid)

        is_valid, msg = ValidationUtilities.validate_amount(1000000000.00)
        self.assertFalse(is_valid)

        # مقدار غلط
        is_valid, msg = ValidationUtilities.validate_amount("not_a_number")
        self.assertFalse(is_valid)


if __name__ == "__main__":
    unittest.main()
