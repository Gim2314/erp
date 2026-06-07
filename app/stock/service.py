from datetime import datetime, timedelta
from decimal import Decimal
from typing import List, Dict, Optional
from bson import ObjectId

from renus.core.model import ModelBase

from app.stock.model import (
    StockEntry, StockEntries,
    StockEntryItem, StockEntryItems,
    StockLedgerEntry, StockLedgerEntries,
    Item, Items,
    Warehouse, Warehouses,
    OpeningStockBalance, OpeningStockBalances,
    OpeningStockItem, OpeningStockItems,
    FiscalYearClosure, FiscalYearClosures
)
from app.accounts.service import AccountingService
from app.accounts.model import FiscalYears, Accounts


class StockService:
    """
    سرویس مدیریت انبار - هسته مرکزی عملیات موجودی
    
    این سرویس مسئولیت ثبت حرکات انبار، به‌روزرسانی دفتر کل انبار و
    ایجاد اسناد حسابداری مرتبط را دارد.
    
    اصول انبارداری رعایت شده:
    1. هر حرکت انبار باید سند انبار داشته باشد
    2. موجودی منفی مجاز نیست (مگر با تنظیم خاص)
    3. ارزش‌گذاری بر اساس روش میانگین موزون متحرک
    4. در صورت فعال بودن موجودی دائمی، سند حسابداری خودکار ایجاد می‌شود
    """

    def __init__(self, request):
        self.request = request
        self.stock_entries = StockEntries(request)
        self.stock_entry_items = StockEntryItems(request)
        self.stock_ledger = StockLedgerEntries(request)
        self.items = Items(request)
        self.warehouses = Warehouses(request)
        self.accounting_service = AccountingService(request)

    def create_stock_entry(
        self,
        company_id: ObjectId,
        voucher_type: str,
        purpose: str,
        posting_date: datetime,
        items: List[Dict],
        from_warehouse: ObjectId = None,
        to_warehouse: ObjectId = None,
        user_remark: str = "",
        create_accounting_entry: bool = True,
        session=None
    ) -> ObjectId:
        """
        ایجاد حواله انبار
        
        Args:
            company_id: شناسه شرکت
            voucher_type: نوع سند (Material Receipt, Material Issue, Material Transfer)
            purpose: هدف حواله
            posting_date: تاریخ ثبت
            items: لیست اقلام شامل item, qty, rate, warehouse
            from_warehouse: انبار مبدأ (برای خروج یا انتقال)
            to_warehouse: انبار مقصد (برای ورود یا انتقال)
            user_remark: توضیحات
            create_accounting_entry: آیا سند حسابداری ایجاد شود؟
            session: جلسه دیتابیس
        
        Returns:
            ObjectId: شناسه حواله ایجاد شده
        """
        
        if not items:
            raise ValueError("حواله باید حداقل یک قلم داشته باشد")
        
        # 1. ایجاد شماره حواله
        voucher_no = self._generate_voucher_no(voucher_type, company_id, session)
        
        # 2. محاسبه مبالغ کل
        total_qty = Decimal('0.00')
        total_amount = Decimal('0.00')
        
        for item_data in items:
            qty = Decimal(str(item_data.get('qty', 0)))
            rate = Decimal(str(item_data.get('rate', 0)))
            amount = qty * rate
            
            total_qty += qty
            total_amount += amount
        
        # 3. ایجاد سند اصلی حواله
        stock_entry_data = {
            "voucher_no": voucher_no,
            "voucher_type": voucher_type,
            "purpose": purpose,
            "posting_date": posting_date,
            "transaction_date": posting_date,
            "status": "Submitted",
            "is_return": False,
            "company": company_id,
            "from_warehouse": from_warehouse,
            "to_warehouse": to_warehouse,
            "user_remark": user_remark,
            "narration": user_remark,
            "total_amount": total_amount,
            "total_qty": total_qty,
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
            "created_by": getattr(self.request, 'user_id', None),
            "approved_by": getattr(self.request, 'user_id', None),
            "approved_at": datetime.now()
        }
        
        if session:
            result = self.stock_entries.collection().insert_one(
                stock_entry_data, session=session
            )
        else:
            result = self.stock_entries.collection().insert_one(stock_entry_data)
        
        entry_id = result.inserted_id
        
        # 4. ایجاد اقلام حواله و ثبت در دفتر کل انبار
        for item_data in items:
            item_id = item_data['item']
            if isinstance(item_id, str):
                item_id = ObjectId(item_id)
            
            qty = Decimal(str(item_data.get('qty', 0)))
            rate = Decimal(str(item_data.get('rate', 0)))
            amount = qty * rate
            
            # تعیین انبار مبدأ و مقصد بر اساس نوع حواله
            s_warehouse = None
            t_warehouse = None
            
            if voucher_type == "Material Receipt":
                t_warehouse = item_data.get('warehouse') or to_warehouse
            elif voucher_type == "Material Issue":
                s_warehouse = item_data.get('warehouse') or from_warehouse
            elif voucher_type == "Material Transfer":
                s_warehouse = item_data.get('s_warehouse') or from_warehouse
                t_warehouse = item_data.get('t_warehouse') or to_warehouse
            
            # ایجاد قلم حواله
            item_doc = {
                "stock_entry": entry_id,
                "item": item_id,
                "qty": qty,
                "transfer_qty": qty,
                "basic_rate": rate,
                "amount": amount,
                "s_warehouse": s_warehouse,
                "t_warehouse": t_warehouse,
                "company": company_id,
                "created_at": datetime.now(),
                "updated_at": datetime.now(),
                "created_by": getattr(self.request, 'user_id', None)
            }
            
            if session:
                self.stock_entry_items.collection().insert_one(item_doc, session=session)
            else:
                self.stock_entry_items.collection().insert_one(item_doc)
            
            # 5. ثبت در دفتر کل انبار
            self._create_stock_ledger_entry(
                entry_id=entry_id,
                voucher_no=voucher_no,
                voucher_type=voucher_type,
                item_id=item_id,
                warehouse_id=t_warehouse or s_warehouse,
                qty=qty,
                rate=rate,
                incoming_qty=qty if voucher_type == "Material Receipt" else Decimal('0.00'),
                outgoing_qty=qty if voucher_type == "Material Issue" else Decimal('0.00'),
                posting_date=posting_date,
                company_id=company_id,
                session=session
            )
            
            # بررسی موجودی منفی
            current_balance = self.get_current_stock(item_id, t_warehouse or s_warehouse)
            if current_balance < 0:
                raise ValueError(
                    f"موجودی کالا منفی شد. کالا: {item_id}, "
                    f"انبار: {t_warehouse or s_warehouse}, موجودی فعلی: {current_balance}"
                )
        
        # 6. ایجاد سند حسابداری (در صورت فعال بودن موجودی دائمی)
        journal_entry_id = None
        if create_accounting_entry:
            journal_entry_id = self._create_accounting_entry(
                entry_id=entry_id,
                company_id=company_id,
                voucher_type=voucher_type,
                items=items,
                from_warehouse=from_warehouse,
                to_warehouse=to_warehouse,
                posting_date=posting_date,
                session=session
            )
            
            # به‌روزرسانی حواله با مرجع سند حسابداری
            if session:
                self.stock_entries.collection().update_one(
                    {"_id": entry_id},
                    {"$set": {"journal_entry": journal_entry_id}},
                    session=session
                )
            else:
                self.stock_entries.collection().update_one(
                    {"_id": entry_id},
                    {"$set": {"journal_entry": journal_entry_id}}
                )
        
        return entry_id

    def _create_stock_ledger_entry(
        self,
        entry_id: ObjectId,
        voucher_no: str,
        voucher_type: str,
        item_id: ObjectId,
        warehouse_id: ObjectId,
        qty: Decimal,
        rate: Decimal,
        incoming_qty: Decimal,
        outgoing_qty: Decimal,
        posting_date: datetime,
        company_id: ObjectId,
        session=None
    ):
        """ثبت حرکت در دفتر کل انبار"""
        
        # دریافت مانده قبلی
        current_balance = self.get_current_stock(item_id, warehouse_id)
        current_value = self.get_stock_value(item_id, warehouse_id)
        
        # محاسبه مانده جدید
        new_balance = current_balance + incoming_qty - outgoing_qty
        movement_value = incoming_qty * rate if incoming_qty > 0 else outgoing_qty * rate
        new_value = current_value + movement_value if incoming_qty > 0 else current_value - movement_value
        
        # محاسبه نرخ ارزش‌گذاری جدید (میانگین موزون)
        valuation_rate = new_value / new_balance if new_balance > 0 else rate
        
        ledger_data = {
            "posting_date": posting_date,
            "posting_time": datetime.now(),
            "creation": datetime.now(),
            "item": item_id,
            "warehouse": warehouse_id,
            "actual_qty": incoming_qty - outgoing_qty,
            "incoming_qty": incoming_qty,
            "outgoing_qty": outgoing_qty,
            "rate": rate,
            "balance_value": new_value,
            "valuation_rate": valuation_rate,
            "voucher_type": voucher_type,
            "voucher_no": voucher_no,
            "company": company_id,
            "stock_balance": new_balance,
            "stock_value": new_value,
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
            "created_by": getattr(self.request, 'user_id', None)
        }
        
        if session:
            self.stock_ledger.collection().insert_one(ledger_data, session=session)
        else:
            self.stock_ledger.collection().insert_one(ledger_data)

    def _create_accounting_entry(
        self,
        entry_id: ObjectId,
        company_id: ObjectId,
        voucher_type: str,
        items: List[Dict],
        from_warehouse: ObjectId = None,
        to_warehouse: ObjectId = None,
        posting_date: datetime = None,
        session=None
    ) -> Optional[ObjectId]:
        """
        ایجاد سند حسابداری برای حرکت انبار
        
        فقط در صورتی که موجودی دائمی فعال باشد اجرا می‌شود
        """
        
        # بررسی فعال بودن موجودی دائمی
        from app.company.model import Companies
        companies = Companies(self.request)
        company = companies.where({"_id": company_id}).first()
        
        if not company or not company.get('enable_perpetual_inventory', False):
            return None
        
        # دریافت حساب‌های پیش‌فرض شرکت
        default_accounts = companies.get_default_accounts(company_id)
        stock_account = default_accounts.get('stock_account')
        
        if not stock_account:
            return None  # حساب موجودی تعریف نشده
        
        lines = []
        total_amount = Decimal('0.00')
        
        for item_data in items:
            item_id = item_data['item']
            if isinstance(item_id, str):
                item_id = ObjectId(item_id)
            
            qty = Decimal(str(item_data.get('qty', 0)))
            rate = Decimal(str(item_data.get('rate', 0)))
            amount = qty * rate
            total_amount += amount
            
            # دریافت حساب‌های کالا
            item = self.items.where({"_id": item_id}).first()
            expense_account = item.get('expense_account') if item else None
            income_account = item.get('income_account') if item else None
            
            if voucher_type == "Material Receipt":
                # بدهکار: حساب موجودی کالا
                # بستانکار: حساب هزینه/خرید
                lines.append({
                    "account": stock_account,
                    "debit": amount,
                    "credit": Decimal('0.00'),
                    "description": f"ورود کالا به انبار"
                })
                
                expense_acc = expense_account or default_accounts.get('expense_account') or default_accounts.get('purchase_account')
                if expense_acc:
                    lines.append({
                        "account": expense_acc,
                        "debit": Decimal('0.00'),
                        "credit": amount,
                        "description": f"هزینه خرید کالا"
                    })
            
            elif voucher_type == "Material Issue":
                # بدهکار: حساب هزینه
                # بستانکار: حساب موجودی کالا
                expense_acc = expense_account or default_accounts.get('expense_account')
                if expense_acc:
                    lines.append({
                        "account": expense_acc,
                        "debit": amount,
                        "credit": Decimal('0.00'),
                        "description": f"خروج کالا از انبار"
                    })
                
                lines.append({
                    "account": stock_account,
                    "debit": Decimal('0.00'),
                    "credit": amount,
                    "description": f"کاهش موجودی کالا"
                })
        
        if len(lines) >= 2:
            return self.accounting_service.create_journal_entry(
                company_id=company_id,
                voucher_type="SE",  # Stock Entry
                posting_date=posting_date or datetime.now(),
                lines=lines,
                narration=f"سند حسابداری حواله انبار",
                reference_doctype="StockEntry",
                reference_docid=entry_id,
                session=session
            )
        
        return None

    def get_current_stock(
        self, 
        item_id: ObjectId, 
        warehouse_id: ObjectId = None
    ) -> Decimal:
        """دریافت موجودی فعلی یک کالا در انبار مشخص"""
        
        query = {"item": item_id}
        if warehouse_id:
            query["warehouse"] = warehouse_id
        
        entries = self.stock_ledger.where(query).get()
        total_qty = Decimal('0.00')
        
        for entry in entries:
            total_qty += Decimal(str(entry.get('actual_qty', 0)))
        
        return total_qty

    def get_stock_value(
        self,
        item_id: ObjectId,
        warehouse_id: ObjectId = None
    ) -> Decimal:
        """دریافت ارزش ریالی موجودی فعلی"""
        
        query = {"item": item_id}
        if warehouse_id:
            query["warehouse"] = warehouse_id
        
        entries = self.stock_ledger.where(query).get()
        
        if not entries:
            return Decimal('0.00')
        
        # آخرین مقدار balance_value را برمی‌گردانیم
        last_entry = entries[-1]
        return Decimal(str(last_entry.get('balance_value', 0)))

    def _generate_voucher_no(
        self,
        voucher_type: str,
        company_id: ObjectId,
        session=None
    ) -> str:
        """تولید شماره حواله یکتا"""
        
        today = datetime.now()
        year_month = today.strftime("%Y%m")
        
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
            count = self.stock_entries.collection().count_documents(query, session=session)
        else:
            count = self.stock_entries.collection().count_documents(query)
        
        return f"{voucher_type[:2]}-{year_month}-{str(count + 1).zfill(5)}"

    def create_opening_stock_balance(
        self,
        company_id: ObjectId,
        fiscal_year_id: ObjectId,
        posting_date: datetime,
        items: List[Dict],
        user_remark: str = "",
        session=None
    ) -> ObjectId:
        """
        ثبت موجودی اول دوره برای سال مالی
        
        Args:
            company_id: شناسه شرکت
            fiscal_year_id: شناسه سال مالی
            posting_date: تاریخ ثبت
            items: لیست اقلام شامل item, warehouse, qty, rate
            user_remark: توضیحات
            session: جلسه دیتابیس
        
        Returns:
            ObjectId: شناسه سند موجودی اول دوره
        """
        
        if not items:
            raise ValueError("موجودی اول دوره باید حداقل یک قلم داشته باشد")
        
        # 1. بررسی بسته نبودن سال مالی
        closure_repo = FiscalYearClosures(self.request)
        if closure_repo.is_fiscal_year_closed(fiscal_year_id):
            raise ValueError("سال مالی مورد نظر بسته شده است و نمی‌توان موجودی اول دوره ثبت کرد")
        
        # 2. تولید شماره سند
        voucher_no = self._generate_opening_voucher_no(company_id, fiscal_year_id, session)
        
        # 3. محاسبه مبالغ کل
        total_qty = Decimal('0.00')
        total_amount = Decimal('0.00')
        
        for item_data in items:
            qty = Decimal(str(item_data.get('qty', 0)))
            rate = Decimal(str(item_data.get('rate', 0)))
            amount = qty * rate
            
            total_qty += qty
            total_amount += amount
        
        # 4. ایجاد سند اصلی موجودی اول دوره
        opening_data = {
            "voucher_no": voucher_no,
            "posting_date": posting_date,
            "fiscal_year": fiscal_year_id,
            "status": "Submitted",
            "company": company_id,
            "user_remark": user_remark,
            "narration": user_remark,
            "total_qty": total_qty,
            "total_amount": total_amount,
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
            "created_by": getattr(self.request, 'user_id', None),
            "approved_by": getattr(self.request, 'user_id', None),
            "approved_at": datetime.now()
        }
        
        if session:
            result = OpeningStockBalances(self.request).collection().insert_one(
                opening_data, session=session
            )
        else:
            result = OpeningStockBalances(self.request).collection().insert_one(opening_data)
        
        opening_id = result.inserted_id
        
        # 5. ایجاد اقلام و ثبت در دفتر کل انبار
        for item_data in items:
            item_id = item_data['item']
            if isinstance(item_id, str):
                item_id = ObjectId(item_id)
            
            warehouse_id = item_data.get('warehouse')
            if isinstance(warehouse_id, str):
                warehouse_id = ObjectId(warehouse_id)
            
            qty = Decimal(str(item_data.get('qty', 0)))
            rate = Decimal(str(item_data.get('rate', 0)))
            amount = qty * rate
            
            # ایجاد قلم موجودی اول دوره
            item_doc = {
                "opening_stock": opening_id,
                "item": item_id,
                "warehouse": warehouse_id,
                "qty": qty,
                "rate": rate,
                "amount": amount,
                "company": company_id,
                "created_at": datetime.now(),
                "updated_at": datetime.now(),
                "created_by": getattr(self.request, 'user_id', None)
            }
            
            if session:
                OpeningStockItems(self.request).collection().insert_one(item_doc, session=session)
            else:
                OpeningStockItems(self.request).collection().insert_one(item_doc)
            
            # 6. ثبت در دفتر کل انبار به عنوان ورودی
            self._create_stock_ledger_entry(
                entry_id=opening_id,
                voucher_no=voucher_no,
                voucher_type="Opening Stock",
                item_id=item_id,
                warehouse_id=warehouse_id,
                qty=qty,
                rate=rate,
                incoming_qty=qty,
                outgoing_qty=Decimal('0.00'),
                posting_date=posting_date,
                company_id=company_id,
                session=session
            )
        
        # 7. ایجاد سند حسابداری برای موجودی اول دوره
        journal_entry_id = self._create_opening_accounting_entry(
            opening_id=opening_id,
            company_id=company_id,
            fiscal_year_id=fiscal_year_id,
            items=items,
            posting_date=posting_date,
            session=session
        )
        
        # به‌روزرسانی سند با مرجع سند حسابداری
        if session:
            OpeningStockBalances(self.request).collection().update_one(
                {"_id": opening_id},
                {"$set": {"journal_entry": journal_entry_id}},
                session=session
            )
        else:
            OpeningStockBalances(self.request).collection().update_one(
                {"_id": opening_id},
                {"$set": {"journal_entry": journal_entry_id}}
            )
        
        return opening_id

    def _create_opening_accounting_entry(
        self,
        opening_id: ObjectId,
        company_id: ObjectId,
        fiscal_year_id: ObjectId,
        items: List[Dict],
        posting_date: datetime,
        session=None
    ) -> Optional[ObjectId]:
        """
        ایجاد سند حسابداری برای موجودی اول دوره
        
        بدهکار: حساب موجودی کالا
        بستانکار: حساب افتتاحیه (سرمایه/سود انباشته)
        """
        
        # دریافت حساب‌های پیش‌فرض شرکت
        from app.company.model import Companies
        companies = Companies(self.request)
        default_accounts = companies.get_default_accounts(company_id)
        
        stock_account = default_accounts.get('stock_account')
        opening_account = default_accounts.get('opening_balance_account') or default_accounts.get('equity_account')
        
        if not stock_account or not opening_account:
            raise ValueError("حساب‌های موجودی یا افتتاحیه در تنظیمات شرکت تعریف نشده است")
        
        lines = []
        total_amount = Decimal('0.00')
        
        for item_data in items:
            item_id = item_data['item']
            if isinstance(item_id, str):
                item_id = ObjectId(item_id)
            
            qty = Decimal(str(item_data.get('qty', 0)))
            rate = Decimal(str(item_data.get('rate', 0)))
            amount = qty * rate
            total_amount += amount
        
        # سطر بدهکار - حساب موجودی کالا
        lines.append({
            "account": stock_account,
            "debit": total_amount,
            "credit": Decimal('0.00'),
            "description": f"موجودی اول دوره کالاها"
        })
        
        # سطر بستانکار - حساب افتتاحیه
        lines.append({
            "account": opening_account,
            "debit": Decimal('0.00'),
            "credit": total_amount,
            "description": f"افتتاحیه سال مالی"
        })
        
        if len(lines) >= 2:
            return self.accounting_service.create_journal_entry(
                company_id=company_id,
                voucher_type="OS",  # Opening Stock
                posting_date=posting_date,
                lines=lines,
                narration=f"سند افتتاحیه موجودی کالا",
                fiscal_year_id=fiscal_year_id,
                reference_doctype="OpeningStockBalance",
                reference_docid=opening_id,
                session=session
            )
        
        return None

    def _generate_opening_voucher_no(
        self,
        company_id: ObjectId,
        fiscal_year_id: ObjectId,
        session=None
    ) -> str:
        """تولید شماره سند موجودی اول دوره"""
        
        today = datetime.now()
        year_prefix = today.strftime("%Y")
        
        query = {
            "company": company_id,
            "fiscal_year": fiscal_year_id
        }
        
        if session:
            count = OpeningStockBalances(self.request).collection().count_documents(query, session=session)
        else:
            count = OpeningStockBalances(self.request).collection().count_documents(query)
        
        return f"OS-{year_prefix}-{str(count + 1).zfill(5)}"

    def close_fiscal_year(
        self,
        company_id: ObjectId,
        fiscal_year_id: ObjectId,
        new_fiscal_year_id: ObjectId,
        closing_date: datetime,
        close_type: str = "Full",
        user_remark: str = "",
        session=None
    ) -> ObjectId:
        """
        بستن سال مالی و انتقال مانده‌ها به سال جدید
        
        Args:
            company_id: شناسه شرکت
            fiscal_year_id: شناسه سال مالی در حال بسته شدن
            new_fiscal_year_id: شناسه سال مالی جدید
            closing_date: تاریخ آخرین روز سال مالی
            close_type: نوع بستن (Full یا Partial)
            user_remark: توضیحات
            session: جلسه دیتابیس
        
        Returns:
            ObjectId: شناسه سند بستن سال مالی
        """
        
        # 1. بررسی تکراری نبودن عملیات بستن
        closure_repo = FiscalYearClosures(self.request)
        if closure_repo.is_fiscal_year_closed(fiscal_year_id):
            raise ValueError("این سال مالی قبلاً بسته شده است")
        
        # 2. دریافت اطلاعات سال‌های مالی
        fiscal_years = FiscalYears(self.request)
        old_fy = fiscal_years.where({"_id": fiscal_year_id}).first()
        new_fy = fiscal_years.where({"_id": new_fiscal_year_id}).first()
        
        if not old_fy or not new_fy:
            raise ValueError("اطلاعات سال مالی یافت نشد")
        
        # 3. تولید شماره سند بستن سال
        closure_no = self._generate_closure_no(company_id, session)
        
        # 4. ایجاد سند بستن سال مالی
        closure_data = {
            "closure_no": closure_no,
            "fiscal_year": fiscal_year_id,
            "fiscal_year_name": old_fy.get('year_name'),
            "new_fiscal_year": new_fiscal_year_id,
            "new_fiscal_year_name": new_fy.get('year_name'),
            "company": company_id,
            "closing_date": closing_date,
            "posting_date": datetime.now(),
            "status": "In Progress",
            "close_type": close_type,
            "carry_forward_leeway": True,
            "create_closing_entries": True,
            "errors": [],
            "warnings": [],
            "user_remark": user_remark,
            "narration": f"بستن سال مالی {old_fy.get('year_name')} و انتقال به {new_fy.get('year_name')}",
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
            "created_by": getattr(self.request, 'user_id', None)
        }
        
        if session:
            result = closure_repo.collection().insert_one(closure_data, session=session)
        else:
            result = closure_repo.collection().insert_one(closure_data)
        
        closure_id = result.inserted_id
        
        try:
            # 5. محاسبه مانده حساب‌های موقت (درآمد و هزینه)
            income_expense_summary = self._calculate_income_expense(
                company_id=company_id,
                fiscal_year_id=fiscal_year_id,
                start_date=old_fy.get('year_start_date'),
                end_date=old_fy.get('year_end_date'),
                session=session
            )
            
            # 6. محاسبه ارزش موجودی پایان دوره
            stock_value = self._calculate_stock_value(
                company_id=company_id,
                until_date=closing_date,
                session=session
            )
            
            # 7. به‌روزرسانی خلاصه عملیات
            update_data = {
                "total_income": income_expense_summary.get('total_income', Decimal('0.00')),
                "total_expense": income_expense_summary.get('total_expense', Decimal('0.00')),
                "net_profit_loss": income_expense_summary.get('net_profit_loss', Decimal('0.00')),
                "total_stock_value": stock_value,
                "status": "Completed",
                "completed_by": getattr(self.request, 'user_id', None),
                "completed_at": datetime.now(),
                "updated_at": datetime.now()
            }
            
            if session:
                closure_repo.collection().update_one(
                    {"_id": closure_id},
                    {"$set": update_data},
                    session=session
                )
            else:
                closure_repo.collection().update_one(
                    {"_id": closure_id},
                    {"$set": update_data}
                )
            
            # 8. ایجاد اسناد حسابداری بستن حساب‌های موقت
            closing_entries = self._create_closing_entries(
                closure_id=closure_id,
                company_id=company_id,
                fiscal_year_id=fiscal_year_id,
                new_fiscal_year_id=new_fiscal_year_id,
                income_expense_summary=income_expense_summary,
                closing_date=closing_date,
                session=session
            )
            
            # 9. ایجاد اسناد افتتاحیه سال جدید
            opening_entries = self._create_opening_entries(
                closure_id=closure_id,
                company_id=company_id,
                fiscal_year_id=new_fiscal_year_id,
                closing_date=closing_date,
                session=session
            )
            
            # 10. به‌روزرسانی نهایی با لیست اسناد ایجاد شده
            final_update = {
                "closing_journal_entries": closing_entries,
                "opening_journal_entries": opening_entries,
                "status": "Completed",
                "updated_at": datetime.now()
            }
            
            if session:
                closure_repo.collection().update_one(
                    {"_id": closure_id},
                    {"$set": final_update},
                    session=session
                )
            else:
                closure_repo.collection().update_one(
                    {"_id": closure_id},
                    {"$set": final_update}
                )
            
            return closure_id
            
        except Exception as e:
            # ثبت خطا و تغییر وضعیت به Failed
            error_update = {
                "status": "Failed",
                "errors": [str(e)],
                "updated_at": datetime.now()
            }
            
            if session:
                closure_repo.collection().update_one(
                    {"_id": closure_id},
                    {"$set": error_update},
                    session=session
                )
            else:
                closure_repo.collection().update_one(
                    {"_id": closure_id},
                    {"$set": error_update}
                )
            
            raise

    def _calculate_income_expense(
        self,
        company_id: ObjectId,
        fiscal_year_id: ObjectId,
        start_date: datetime,
        end_date: datetime,
        session=None
    ) -> Dict:
        """محاسبه کل درآمد و هزینه در یک سال مالی"""
        
        # دریافت حساب‌های درآمد و هزینه
        accounts = Accounts(self.request)
        
        income_accounts = accounts.where({
            "company": company_id,
            "account_type": "Income"
        }).get()
        
        expense_accounts = accounts.where({
            "company": company_id,
            "account_type": "Expense"
        }).get()
        
        income_account_ids = [acc['_id'] for acc in income_accounts]
        expense_account_ids = [acc['_id'] for acc in expense_accounts]
        
        # دریافت اسناد حسابداری در بازه زمانی
        from app.accounts.model import JournalEntryLines, JournalEntries
        journal_lines = JournalEntryLines(self.request)
        journal_entries = JournalEntries(self.request)
        
        entries = journal_entries.where({
            "company": company_id,
            "fiscal_year": fiscal_year_id,
            "status": "Submitted",
            "posting_date": {"$gte": start_date, "$lte": end_date}
        }).get()
        
        entry_ids = [e['_id'] for e in entries]
        
        lines = journal_lines.where({
            "journal_entry": {"$in": entry_ids}
        }).get()
        
        total_income = Decimal('0.00')
        total_expense = Decimal('0.00')
        
        for line in lines:
            account_id = line.get('account')
            credit = Decimal(str(line.get('credit', 0)))
            debit = Decimal(str(line.get('debit', 0)))
            
            if account_id in income_account_ids:
                # حساب‌های درآمد: بستانکار افزایش می‌یابند
                total_income += credit
            elif account_id in expense_account_ids:
                # حساب‌های هزینه: بدهکار افزایش می‌یابند
                total_expense += debit
        
        net_profit_loss = total_income - total_expense
        
        return {
            "total_income": total_income,
            "total_expense": total_expense,
            "net_profit_loss": net_profit_loss
        }

    def _calculate_stock_value(
        self,
        company_id: ObjectId,
        until_date: datetime,
        session=None
    ) -> Decimal:
        """محاسبه ارزش کل موجودی کالا تا یک تاریخ مشخص"""
        
        # دریافت تمام اقلام شرکت
        items = Items(self.request).where({"company": company_id}).get()
        
        total_stock_value = Decimal('0.00')
        
        for item in items:
            item_id = item['_id']
            
            # دریافت تمام انبارهای شرکت
            warehouses = Warehouses(self.request).where({"company": company_id}).get()
            
            for warehouse in warehouses:
                warehouse_id = warehouse['_id']
                
                # دریافت آخرین مقدار ارزش موجودی از دفتر کل
                ledger_entries = StockLedgerEntries(self.request).where({
                    "item": item_id,
                    "warehouse": warehouse_id,
                    "posting_date": {"$lte": until_date}
                }).get()
                
                if ledger_entries:
                    last_entry = ledger_entries[-1]
                    total_stock_value += Decimal(str(last_entry.get('balance_value', 0)))
        
        return total_stock_value

    def _create_closing_entries(
        self,
        closure_id: ObjectId,
        company_id: ObjectId,
        fiscal_year_id: ObjectId,
        new_fiscal_year_id: ObjectId,
        income_expense_summary: Dict,
        closing_date: datetime,
        session=None
    ) -> List[ObjectId]:
        """ایجاد اسناد حسابداری برای بستن حساب‌های موقت"""
        
        closing_entries = []
        
        # دریافت حساب‌های درآمد و هزینه
        accounts = Accounts(self.request)
        
        income_accounts = accounts.where({
            "company": company_id,
            "account_type": "Income"
        }).get()
        
        expense_accounts = accounts.where({
            "company": company_id,
            "account_type": "Expense"
        }).get()
        
        # دریافت حساب سود و زیان انباشته
        from app.company.model import Companies
        companies = Companies(self.request)
        default_accounts = companies.get_default_accounts(company_id)
        pl_account = default_accounts.get('profit_loss_account') or default_accounts.get('equity_account')
        
        if not pl_account:
            raise ValueError("حساب سود و زیان در تنظیمات شرکت تعریف نشده است")
        
        lines = []
        
        # بستن حساب‌های درآمد (بدهکار کردن برای صفر کردن)
        for acc in income_accounts:
            # دریافت مانده حساب
            account_balance = self._get_account_balance(
                account_id=acc['_id'],
                fiscal_year_id=fiscal_year_id,
                session=session
            )
            
            if account_balance > 0:
                lines.append({
                    "account": acc['_id'],
                    "debit": account_balance,
                    "credit": Decimal('0.00'),
                    "description": f"بستن حساب درآمد: {acc.get('account_name')}"
                })
        
        # بستن حساب‌های هزینه (بستانکار کردن برای صفر کردن)
        for acc in expense_accounts:
            account_balance = self._get_account_balance(
                account_id=acc['_id'],
                fiscal_year_id=fiscal_year_id,
                session=session
            )
            
            if account_balance > 0:
                lines.append({
                    "account": acc['_id'],
                    "debit": Decimal('0.00'),
                    "credit": account_balance,
                    "description": f"بستن حساب هزینه: {acc.get('account_name')}"
                })
        
        # سطر نهایی - انتقال به حساب سود و زیان انباشته
        net_profit = income_expense_summary.get('net_profit_loss', Decimal('0.00'))
        
        if net_profit > 0:
            # سود: بستانکار کردن حساب سود انباشته
            lines.append({
                "account": pl_account,
                "debit": Decimal('0.00'),
                "credit": net_profit,
                "description": "انتقال سود خالص به سود انباشته"
            })
        elif net_profit < 0:
            # زیان: بدهکار کردن حساب سود انباشته
            lines.append({
                "account": pl_account,
                "debit": abs(net_profit),
                "credit": Decimal('0.00'),
                "description": "انتقال زیان خالص به سود انباشته"
            })
        
        if len(lines) >= 2:
            entry_id = self.accounting_service.create_journal_entry(
                company_id=company_id,
                voucher_type="FYC",  # Fiscal Year Close
                posting_date=closing_date,
                lines=lines,
                narration=f"بستن حساب‌های موقت سال مالی",
                fiscal_year_id=fiscal_year_id,
                reference_doctype="FiscalYearClosure",
                reference_docid=closure_id,
                session=session
            )
            closing_entries.append(entry_id)
        
        return closing_entries

    def _create_opening_entries(
        self,
        closure_id: ObjectId,
        company_id: ObjectId,
        fiscal_year_id: ObjectId,
        closing_date: datetime,
        session=None
    ) -> List[ObjectId]:
        """ایجاد اسناد افتتاحیه برای سال مالی جدید"""
        
        opening_entries = []
        
        # دریافت حساب‌های دائم (دارایی، بدهی، سرمایه)
        accounts = Accounts(self.request)
        
        permanent_accounts = accounts.where({
            "company": company_id,
            "account_type": {"$in": ["Asset", "Liability", "Equity"]}
        }).get()
        
        lines = []
        
        for acc in permanent_accounts:
            # دریافت مانده حساب تا پایان سال قبل
            balance = self._get_account_balance_permanent(
                account_id=acc['_id'],
                until_date=closing_date,
                session=session
            )
            
            if balance != 0:
                account_type = acc.get('account_type')
                
                if account_type == "Asset":
                    # دارایی: مانده بدهکار منتقل می‌شود
                    if balance > 0:
                        lines.append({
                            "account": acc['_id'],
                            "debit": balance,
                            "credit": Decimal('0.00'),
                            "description": f"افتتاحیه حساب دارایی: {acc.get('account_name')}"
                        })
                
                elif account_type == "Liability":
                    # بدهی: مانده بستانکار منتقل می‌شود
                    if balance > 0:
                        lines.append({
                            "account": acc['_id'],
                            "debit": Decimal('0.00'),
                            "credit": balance,
                            "description": f"افتتاحیه حساب بدهی: {acc.get('account_name')}"
                        })
                
                elif account_type == "Equity":
                    # سرمایه: مانده بستانکار منتقل می‌شود
                    if balance > 0:
                        lines.append({
                            "account": acc['_id'],
                            "debit": Decimal('0.00'),
                            "credit": balance,
                            "description": f"افتتاحیه حساب سرمایه: {acc.get('account_name')}"
                        })
        
        if len(lines) >= 2:
            entry_id = self.accounting_service.create_journal_entry(
                company_id=company_id,
                voucher_type="FYC",  # Fiscal Year Close
                posting_date=closing_date + timedelta(days=1),
                lines=lines,
                narration=f"اسناد افتتاحیه سال مالی جدید",
                fiscal_year_id=fiscal_year_id,
                reference_doctype="FiscalYearClosure",
                reference_docid=closure_id,
                session=session
            )
            opening_entries.append(entry_id)
        
        return opening_entries

    def _get_account_balance(
        self,
        account_id: ObjectId,
        fiscal_year_id: ObjectId,
        session=None
    ) -> Decimal:
        """دریافت مانده یک حساب در یک سال مالی"""
        
        from app.accounts.model import JournalEntryLines, JournalEntries
        
        journal_entries = JournalEntries(self.request)
        journal_lines = JournalEntryLines(self.request)
        
        fiscal_years = FiscalYears(self.request)
        fy = fiscal_years.where({"_id": fiscal_year_id}).first()
        
        if not fy:
            return Decimal('0.00')
        
        entries = journal_entries.where({
            "fiscal_year": fiscal_year_id,
            "status": "Submitted",
            "posting_date": {"$gte": fy.get('year_start_date'), "$lte": fy.get('year_end_date')}
        }).get()
        
        entry_ids = [e['_id'] for e in entries]
        
        lines = journal_lines.where({
            "journal_entry": {"$in": entry_ids},
            "account": account_id
        }).get()
        
        total_debit = Decimal('0.00')
        total_credit = Decimal('0.00')
        
        for line in lines:
            total_debit += Decimal(str(line.get('debit', 0)))
            total_credit += Decimal(str(line.get('credit', 0)))
        
        return total_debit - total_credit

    def _get_account_balance_permanent(
        self,
        account_id: ObjectId,
        until_date: datetime,
        session=None
    ) -> Decimal:
        """دریافت مانده دائمی یک حساب تا یک تاریخ"""
        
        from app.accounts.model import JournalEntryLines, JournalEntries
        
        journal_entries = JournalEntries(self.request)
        journal_lines = JournalEntryLines(self.request)
        
        entries = journal_entries.where({
            "status": "Submitted",
            "posting_date": {"$lte": until_date}
        }).get()
        
        entry_ids = [e['_id'] for e in entries]
        
        lines = journal_lines.where({
            "journal_entry": {"$in": entry_ids},
            "account": account_id
        }).get()
        
        total_debit = Decimal('0.00')
        total_credit = Decimal('0.00')
        
        for line in lines:
            total_debit += Decimal(str(line.get('debit', 0)))
            total_credit += Decimal(str(line.get('credit', 0)))
        
        return total_debit - total_credit

    def _generate_closure_no(
        self,
        company_id: ObjectId,
        session=None
    ) -> str:
        """تولید شماره سند بستن سال مالی"""
        
        today = datetime.now()
        year_prefix = today.strftime("%Y")
        
        query = {
            "company": company_id,
            "closure_no": {"$regex": f"^FYC-{year_prefix}"}
        }
        
        if session:
            count = FiscalYearClosures(self.request).collection().count_documents(query, session=session)
        else:
            count = FiscalYearClosures(self.request).collection().count_documents(query)
        
        return f"FYC-{year_prefix}-{str(count + 1).zfill(5)}"
