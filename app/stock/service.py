from datetime import datetime
from decimal import Decimal
from typing import List, Dict, Optional
from bson import ObjectId

from renus.core.model import ModelBase

from app.stock.model import (
    StockEntry, StockEntries,
    StockEntryItem, StockEntryItems,
    StockLedgerEntry, StockLedgerEntries,
    Item, Items,
    Warehouse, Warehouses
)
from app.accounts.service import AccountingService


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
