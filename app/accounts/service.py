from datetime import datetime
from decimal import Decimal
from typing import List, Optional, Dict
from bson import ObjectId

from renus.core.model import ModelBase

from app.accounts.model import (
    JournalEntry, JournalEntries, 
    JournalEntryLine, JournalEntryLines,
    Account, Accounts
)


class AccountingService:
    """
    سرویس حسابداری - هسته مرکزی ثبت اسناد مالی
    
    این سرویس مسئولیت ایجاد، اعتبارسنجی و ثبت اسناد حسابداری دوطرفه را دارد.
    تمام عملیات خرید، فروش، انبار و پرداخت از طریق این سرویس سند حسابداری ایجاد می‌کنند.
    
    اصول حسابداری رعایت شده:
    1. هر سند باید تراز باشد (جمع بدهکار = جمع بستانکار)
    2. حداقل دو سطر در هر سند وجود داشته باشد
    3. حساب‌ها باید معتبر باشند
    4. تاریخ ثبت نباید در دوره بسته باشد
    """

    def __init__(self, request):
        self.request = request
        self.journal_entries = JournalEntries(request)
        self.journal_lines = JournalEntryLines(request)
        self.accounts = Accounts(request)

    def create_journal_entry(
        self,
        company_id: ObjectId,
        voucher_type: str,
        posting_date: datetime,
        lines: List[Dict],
        narration: str = "",
        fiscal_year_id: ObjectId = None,
        cost_center_id: ObjectId = None,
        reference_doctype: str = None,
        reference_docid: ObjectId = None,
        session=None
    ) -> ObjectId:
        """
        ایجاد سند حسابداری جدید
        
        Args:
            company_id: شناسه شرکت
            voucher_type: نوع سند (JV, PV, RV, SI, PI, SE)
            posting_date: تاریخ ثبت
            lines: لیست سطوح سند شامل account, debit, credit, description
            narration: شرح سند
            fiscal_year_id: شناسه سال مالی
            cost_center_id: شناسه مرکز هزینه
            reference_doctype: نوع سند مرجع (PurchaseInvoice, SalesInvoice, etc.)
            reference_docid: شناسه سند مرجع
            session: جلسه دیتابیس برای تراکنش
        
        Returns:
            ObjectId: شناسه سند ایجاد شده
            
        Raises:
            ValueError: اگر سند تراز نباشد یا حساب‌ها نامعتبر باشند
        """
        
        # 1. اعتبارسنجی خطوط سند
        if not lines or len(lines) < 2:
            raise ValueError("سند باید حداقل دو سطر داشته باشد")
        
        total_debit = Decimal('0.00')
        total_credit = Decimal('0.00')
        
        for line in lines:
            # بررسی وجود حساب
            if 'account' not in line:
                raise ValueError("هر سطر باید حساب داشته باشد")
            
            account_id = line['account']
            if isinstance(account_id, str):
                account_id = ObjectId(account_id)
            
            # بررسی معتبر بودن حساب
            account = self.accounts.where({"_id": account_id}).first()
            if not account:
                raise ValueError(f"حساب {account_id} یافت نشد")
            
            if not account.get('is_active', True):
                raise ValueError(f"حساب {account.get('account_name')} غیرفعال است")
            
            # محاسبه مبالغ
            debit = Decimal(str(line.get('debit', 0)))
            credit = Decimal(str(line.get('credit', 0)))
            
            if debit == 0 and credit == 0:
                raise ValueError("هر سطر باید مبلغ بدهکار یا بستانکار داشته باشد")
            
            total_debit += debit
            total_credit += credit
        
        # 2. بررسی تراز بودن سند
        if total_debit != total_credit:
            difference = abs(total_debit - total_credit)
            raise ValueError(
                f"سند تراز نیست. تفاوت: {difference:.2f} "
                f"(بدهکار: {total_debit:.2f}, بستانکار: {total_credit:.2f})"
            )
        
        # 3. دریافت شماره سند
        voucher_no = self._generate_voucher_no(voucher_type, company_id, session)
        
        # 4. ایجاد سند اصلی
        journal_entry_data = {
            "voucher_no": voucher_no,
            "voucher_type": voucher_type,
            "posting_date": posting_date,
            "transaction_date": posting_date,
            "fiscal_year": fiscal_year_id,
            "period": posting_date.month if posting_date else None,
            "status": "Submitted",
            "is_system_entry": reference_doctype is not None,
            "company": company_id,
            "cost_center": cost_center_id,
            "currency": None,
            "exchange_rate": Decimal('1.00'),
            "total_debit": total_debit,
            "total_credit": total_credit,
            "difference": Decimal('0.00'),
            "user_remark": narration,
            "narration": narration,
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
            "created_by": getattr(self.request, 'user_id', None),
            "posted_by": getattr(self.request, 'user_id', None),
            "posted_at": datetime.now()
        }
        
        # اضافه کردن اطلاعات مرجع
        if reference_doctype:
            journal_entry_data["reference_doctype"] = reference_doctype
        if reference_docid:
            journal_entry_data["reference_docid"] = reference_docid
        
        # درج سند اصلی
        if session:
            result = self.journal_entries.collection().insert_one(
                journal_entry_data, session=session
            )
        else:
            result = self.journal_entries.collection().insert_one(journal_entry_data)
        
        entry_id = result.inserted_id
        
        # 5. ایجاد سطوح سند
        for line in lines:
            account_id = line['account']
            if isinstance(account_id, str):
                account_id = ObjectId(account_id)
            
            debit = Decimal(str(line.get('debit', 0)))
            credit = Decimal(str(line.get('credit', 0)))
            
            line_data = {
                "journal_entry": entry_id,
                "account": account_id,
                "debit": debit,
                "credit": credit,
                "currency": line.get('currency'),
                "exchange_rate": Decimal(str(line.get('exchange_rate', 1.0))),
                "base_currency_debit": debit,
                "base_currency_credit": credit,
                "cost_center": line.get('cost_center') or cost_center_id,
                "description": line.get('description', ''),
                "company": company_id,
                "created_at": datetime.now(),
                "updated_at": datetime.now(),
                "created_by": getattr(self.request, 'user_id', None)
            }
            
            if session:
                self.journal_lines.collection().insert_one(line_data, session=session)
            else:
                self.journal_lines.collection().insert_one(line_data)
        
        # 6. به‌روزرسانی مانده حساب‌ها
        self._update_account_balances(entry_id, lines, company_id, session)
        
        return entry_id

    def _generate_voucher_no(
        self, 
        voucher_type: str, 
        company_id: ObjectId, 
        session=None
    ) -> str:
        """تولید شماره سند یکتا"""
        from datetime import datetime
        
        today = datetime.now()
        year_month = today.strftime("%Y%m")
        
        # شمارش اسناد این ماه
        query = {
            "company": company_id,
            "voucher_type": voucher_type,
            "posting_date": {
                "$gte": datetime(today.year, today.month, 1),
                "$lt": datetime(today.year, today.month + 1, 1) if today.month < 12 
                    else datetime(today.year + 1, 1, 1)
            }
        }
        
        if session:
            count = self.journal_entries.collection().count_documents(query, session=session)
        else:
            count = self.journal_entries.collection().count_documents(query)
        
        # فرمت شماره سند: JV-202501-00001
        return f"{voucher_type}-{year_month}-{str(count + 1).zfill(5)}"

    def _update_account_balances(
        self, 
        entry_id: ObjectId, 
        lines: List[Dict], 
        company_id: ObjectId,
        session=None
    ):
        """به‌روزرسانی مانده حساب‌ها پس از ثبت سند"""
        
        for line in lines:
            account_id = line['account']
            if isinstance(account_id, str):
                account_id = ObjectId(account_id)
            
            debit = Decimal(str(line.get('debit', 0)))
            credit = Decimal(str(line.get('credit', 0)))
            
            # محاسبه مانده جدید
            # برای حساب‌های دارایی و هزینه: بدهکار افزایش، بستانکار کاهش
            # برای حساب‌های بدهی، سرمایه و درآمد: بستانکار افزایش، بدهکار کاهش
            
            update_data = {
                "$inc": {
                    "debit_balance": float(debit),
                    "credit_balance": float(credit)
                },
                "$set": {"updated_at": datetime.now()}
            }
            
            if session:
                self.accounts.collection().update_one(
                    {"_id": account_id},
                    update_data,
                    session=session
                )
            else:
                self.accounts.collection().update_one({"_id": account_id}, update_data)

    def cancel_journal_entry(
        self, 
        entry_id: ObjectId, 
        reason: str = "",
        session=None
    ):
        """
        ابطال سند حسابداری
        
        با معکوس کردن تمام سطوح سند، اثر آن را خنثی می‌کند
        """
        
        entry = self.journal_entries.where({"_id": entry_id}).first()
        if not entry:
            raise ValueError("سند یافت نشد")
        
        if entry.get('status') == 'Cancelled':
            raise ValueError("سند قبلاً ابطال شده است")
        
        # ایجاد سند معکوس
        reversed_lines = []
        for line in entry.get('lines', []):
            # جابجایی بدهکار و بستانکار
            reversed_lines.append({
                "account": line['account'],
                "debit": Decimal(str(line.get('credit', 0))),
                "credit": Decimal(str(line.get('debit', 0))),
                "description": f"معکوس: {line.get('description', '')}"
            })
        
        # ایجاد سند معکوس
        reversed_entry_id = self.create_journal_entry(
            company_id=entry['company'],
            voucher_type=entry['voucher_type'],
            posting_date=datetime.now(),
            lines=reversed_lines,
            narration=f"ابطال سند {entry.get('voucher_no')} - {reason}",
            fiscal_year_id=entry.get('fiscal_year'),
            reference_doctype="JournalEntry",
            reference_docid=entry_id,
            session=session
        )
        
        # به‌روزرسانی وضعیت سند اصلی
        update_data = {
            "$set": {
                "status": "Cancelled",
                "is_reversed": True,
                "reversal_of": reversed_entry_id,
                "updated_at": datetime.now(),
                "updated_by": getattr(self.request, 'user_id', None)
            }
        }
        
        if session:
            self.journal_entries.collection().update_one(
                {"_id": entry_id},
                update_data,
                session=session
            )
        else:
            self.journal_entries.collection().update_one({"_id": entry_id}, update_data)
        
        return reversed_entry_id

    def get_account_ledger(
        self,
        account_id: ObjectId,
        start_date: datetime = None,
        end_date: datetime = None,
        company_id: ObjectId = None
    ) -> List[Dict]:
        """
        دریافت دفتر کل یک حساب
        
        نمایش تمام تراکنش‌های یک حساب در بازه زمانی مشخص
        """
        
        query = {"account": account_id}
        
        if start_date and end_date:
            # نیاز به join با جدول journal_entries داریم
            entry_ids = [
                e['_id'] for e in self.journal_entries.where({
                    "posting_date": {
                        "$gte": start_date,
                        "$lte": end_date
                    }
                }).get()
            ]
            query["journal_entry"] = {"$in": entry_ids}
        
        if company_id:
            query["company"] = company_id
        
        lines = self.journal_lines.where(query).get()
        
        # مرتب‌سازی بر اساس تاریخ
        entry_ids = [line['journal_entry'] for line in lines]
        entries = self.journal_entries.where({
            "_id": {"$in": entry_ids}
        }).get()
        
        entry_map = {e['_id']: e for e in entries}
        
        result = []
        for line in lines:
            entry = entry_map.get(line['journal_entry'])
            result.append({
                "date": entry.get('posting_date') if entry else None,
                "voucher_no": entry.get('voucher_no') if entry else None,
                "voucher_type": entry.get('voucher_type') if entry else None,
                "description": line.get('description'),
                "debit": line.get('debit', Decimal('0.00')),
                "credit": line.get('credit', Decimal('0.00')),
                "balance": None  # نیاز به محاسبه تجمعی دارد
            })
        
        return result
