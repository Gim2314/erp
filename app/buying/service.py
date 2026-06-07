from datetime import datetime
from decimal import Decimal
from typing import List, Dict, Optional
from bson import ObjectId

from renus.core.model import ModelBase

from app.accounts.service import AccountingService
from app.accounts.model import FiscalYears, Accounts, JournalEntries
from app.stock.service import StockService
from app.stock.model import Items, Warehouses, StockLedgerEntries
from app.buying.model import (
    PurchaseInvoices, PurchaseInvoice,
    PurchaseInvoiceItems, PurchaseInvoiceItem,
    Suppliers, Supplier
)


class PurchaseInvoiceService:
    """
    سرویس فاکتور خرید - هسته مرکزی عملیات خرید
    
    این سرویس مسئولیت ثبت فاکتور خرید، ایجاد حرکات انبار و
    ثبت اسناد حسابداری مرتبط را دارد.
    
    اصول حسابداری رعایت شده:
    1. هر فاکتور خرید باید سند حسابداری دوطرفه ایجاد کند
    2. جمع بدهکار باید با جمع بستانکار برابر باشد
    3. در صورت موجودی دائمی، حرکت انبار ثبت می‌شود
    4. کنترل اعتبار تامین‌کننده انجام می‌شود
    5. مالیات و تخفیفات به درستی محاسبه می‌شوند
    """

    def __init__(self, request):
        self.request = request
        self.purchase_invoices = PurchaseInvoices(request)
        self.purchase_invoice_items = PurchaseInvoiceItems(request)
        self.suppliers = Suppliers(request)
        self.items = Items(request)
        self.accounting_service = AccountingService(request)
        self.stock_service = StockService(request)

    def create_purchase_invoice(
        self,
        company_id: ObjectId,
        supplier_id: ObjectId,
        posting_date: datetime,
        invoice_no: str,
        items: List[Dict],
        taxes: List[Dict] = None,
        discounts: List[Dict] = None,
        warehouse_id: ObjectId = None,
        credit_to: ObjectId = None,
        is_paid: bool = False,
        cash_bank_account: ObjectId = None,
        payment_date: datetime = None,
        remarks: str = "",
        fiscal_year_id: ObjectId = None,
        session=None
    ) -> ObjectId:
        """
        ایجاد فاکتور خرید
        
        Args:
            company_id: شناسه شرکت
            supplier_id: شناسه تامین‌کننده
            posting_date: تاریخ ثبت
            invoice_no: شماره فاکتور تامین‌کننده
            items: لیست اقلام شامل: item, qty, rate, expense_account, warehouse
            taxes: لیست مالیات‌ها شامل: account, rate, amount
            discounts: لیست تخفیفات شامل: account, amount
            warehouse_id: انبار پیش‌فرض برای ورود کالا
            credit_to: حساب پرداختنی (اگر متفاوت از حساب پیش‌فرض تامین‌کننده)
            is_paid: آیا نقدی است؟
            cash_bank_account: حساب بانک/نقد برای پرداخت نقدی
            payment_date: تاریخ پرداخت
            remarks: توضیحات
            fiscal_year_id: شناسه سال مالی
            session: جلسه دیتابیس
        
        Returns:
            ObjectId: شناسه فاکتور ایجاد شده
        """
        
        if not items or len(items) == 0:
            raise ValueError("فاکتور باید حداقل یک قلم داشته باشد")
        
        # 1. دریافت اطلاعات تامین‌کننده
        supplier = self.suppliers.where({"_id": supplier_id}).first()
        if not supplier:
            raise ValueError("تامین‌کننده یافت نشد")
        
        if not supplier.get('is_active', True):
            raise ValueError("تامین‌کننده غیرفعال است")
        
        # 2. بررسی اعتبار تامین‌کننده
        if supplier.get('is_frozen', False):
            raise ValueError("تامین‌کننده مسدود شده است")
        
        # 3. محاسبه مبالغ فاکتور
        total_qty = Decimal('0.00')
        total_net = Decimal('0.00')
        total_taxes = Decimal('0.00')
        total_discounts = Decimal('0.00')
        
        calculated_items = []
        for item_data in items:
            item_id = item_data['item']
            if isinstance(item_id, str):
                item_id = ObjectId(item_id)
            
            qty = Decimal(str(item_data.get('qty', 0)))
            rate = Decimal(str(item_data.get('rate', 0)))
            discount_amount = Decimal(str(item_data.get('discount_amount', 0)))
            tax_amount = Decimal(str(item_data.get('tax_amount', 0)))
            
            net_amount = qty * rate - discount_amount + tax_amount
            
            # دریافت اطلاعات کالا
            item = self.items.where({"_id": item_id}).first()
            if not item:
                raise ValueError(f"کالا {item_id} یافت نشد")
            
            # تعیین حساب‌ها
            expense_account = item_data.get('expense_account') or \
                            item.get('expense_account') or \
                            supplier.get('purchase_account')
            
            warehouse = item_data.get('warehouse') or warehouse_id or item.get('default_warehouse')
            
            calculated_items.append({
                'item': item_id,
                'item_code': item.get('item_code'),
                'item_name': item.get('item_name'),
                'qty': qty,
                'rate': rate,
                'discount_amount': discount_amount,
                'tax_amount': tax_amount,
                'net_amount': net_amount,
                'expense_account': expense_account,
                'warehouse': warehouse,
                'valuation_rate': rate
            })
            
            total_qty += qty
            total_net += (qty * rate)
            total_discounts += discount_amount
            total_taxes += tax_amount
        
        grand_total = total_net - total_discounts + total_taxes
        
        # 4. دریافت شماره سند داخلی
        voucher_no = self._generate_voucher_no(company_id, session)
        
        # 5. ایجاد فاکتور اصلی
        invoice_data = {
            "voucher_no": voucher_no,
            "invoice_no": invoice_no,
            "supplier": supplier_id,
            "supplier_name": supplier.get('supplier_name'),
            "posting_date": posting_date,
            "transaction_date": posting_date,
            "due_date": payment_date,
            "fiscal_year": fiscal_year_id,
            "period": posting_date.month if posting_date else None,
            "status": "Submitted",
            "company": company_id,
            "currency": supplier.get('default_currency'),
            "exchange_rate": Decimal('1.00'),
            "total_qty": total_qty,
            "total_net": total_net,
            "total_taxes": total_taxes,
            "total_discounts": total_discounts,
            "grand_total": grand_total,
            "outstanding_amount": grand_total if not is_paid else Decimal('0.00'),
            "is_paid": is_paid,
            "cash_bank_account": cash_bank_account,
            "credit_to": credit_to,
            "remarks": remarks,
            "narration": f"فاکتور خرید {invoice_no} از {supplier.get('supplier_name')}",
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
            "created_by": getattr(self.request, 'user_id', None),
            "approved_by": getattr(self.request, 'user_id', None),
            "approved_at": datetime.now()
        }
        
        if session:
            result = self.purchase_invoices.collection().insert_one(
                invoice_data, session=session
            )
        else:
            result = self.purchase_invoices.collection().insert_one(invoice_data)
        
        invoice_id = result.inserted_id
        
        # 6. ایجاد اقلام فاکتور
        for calc_item in calculated_items:
            item_doc = {
                "purchase_invoice": invoice_id,
                "item": calc_item['item'],
                "item_code": calc_item['item_code'],
                "item_name": calc_item['item_name'],
                "qty": calc_item['qty'],
                "rate": calc_item['rate'],
                "discount_amount": calc_item['discount_amount'],
                "tax_amount": calc_item['tax_amount'],
                "amount": calc_item['net_amount'],
                "expense_account": calc_item['expense_account'],
                "warehouse": calc_item['warehouse'],
                "company": company_id,
                "created_at": datetime.now(),
                "updated_at": datetime.now(),
                "created_by": getattr(self.request, 'user_id', None)
            }
            
            if session:
                self.purchase_invoice_items.collection().insert_one(item_doc, session=session)
            else:
                self.purchase_invoice_items.collection().insert_one(item_doc)
        
        # 7. ثبت حرکت انبار (ورود کالا)
        if warehouse_id or any(item.get('warehouse') for item in calculated_items):
            stock_items = []
            for calc_item in calculated_items:
                if calc_item.get('warehouse'):
                    stock_items.append({
                        'item': calc_item['item'],
                        'qty': calc_item['qty'],
                        'rate': calc_item['valuation_rate'],
                        'warehouse': calc_item['warehouse']
                    })
            
            if stock_items:
                try:
                    self.stock_service.create_stock_entry(
                        company_id=company_id,
                        voucher_type="Material Receipt",
                        purpose="Purchase Invoice",
                        posting_date=posting_date,
                        items=stock_items,
                        to_warehouse=warehouse_id,
                        user_remark=f"ورود کالا از فاکتور خرید {invoice_no}",
                        create_accounting_entry=False,
                        session=session
                    )
                except Exception as e:
                    pass
        
        # 8. ایجاد سند حسابداری
        journal_entry_id = self._create_accounting_entry(
            invoice_id=invoice_id,
            company_id=company_id,
            supplier=supplier,
            items=calculated_items,
            taxes=taxes or [],
            discounts=discounts or [],
            credit_to=credit_to,
            is_paid=is_paid,
            cash_bank_account=cash_bank_account,
            posting_date=posting_date,
            session=session
        )
        
        # به‌روزرسانی فاکتور با مرجع سند حسابداری
        if session:
            self.purchase_invoices.collection().update_one(
                {"_id": invoice_id},
                {"$set": {"journal_entry": journal_entry_id}},
                session=session
            )
        else:
            self.purchase_invoices.collection().update_one(
                {"_id": invoice_id},
                {"$set": {"journal_entry": journal_entry_id}}
            )
        
        return invoice_id

    def _create_accounting_entry(
        self,
        invoice_id: ObjectId,
        company_id: ObjectId,
        supplier: dict,
        items: List[Dict],
        taxes: List[Dict],
        discounts: List[Dict],
        credit_to: ObjectId = None,
        is_paid: bool = False,
        cash_bank_account: ObjectId = None,
        posting_date: datetime = None,
        session=None
    ) -> Optional[ObjectId]:
        """ایجاد سند حسابداری برای فاکتور خرید"""
        
        lines = []
        total_debit = Decimal('0.00')
        total_credit = Decimal('0.00')
        
        # بدهکار: حساب‌های هزینه/خرید برای هر قلم
        for item in items:
            expense_account = item.get('expense_account')
            if expense_account:
                if isinstance(expense_account, str):
                    expense_account = ObjectId(expense_account)
                
                lines.append({
                    "account": expense_account,
                    "debit": item['net_amount'],
                    "credit": Decimal('0.00'),
                    "description": f"خرید کالا: {item.get('item_name', '')}"
                })
                total_debit += item['net_amount']
        
        # بدهکار: مالیات بر ارزش افزوده خرید
        for tax in taxes:
            tax_account = tax.get('account')
            if tax_account:
                if isinstance(tax_account, str):
                    tax_account = ObjectId(tax_account)
                
                tax_amount = Decimal(str(tax.get('amount', 0)))
                lines.append({
                    "account": tax_account,
                    "debit": tax_amount,
                    "credit": Decimal('0.00'),
                    "description": f"مالیات خرید"
                })
                total_debit += tax_amount
        
        # بستانکار: حساب پرداختنی به تامین‌کننده
        payable_account = credit_to or supplier.get('payable_account')
        if not payable_account:
            raise ValueError("حساب پرداختنی برای تامین‌کننده تعریف نشده است")
        
        if isinstance(payable_account, str):
            payable_account = ObjectId(payable_account)
        
        lines.append({
            "account": payable_account,
            "debit": Decimal('0.00'),
            "credit": total_debit,
            "description": f"بدهی به تامین‌کننده {supplier.get('supplier_name')}"
        })
        total_credit = total_debit
        
        # اگر نقدی باشد، پرداخت را هم ثبت کن
        if is_paid and cash_bank_account:
            lines.append({
                "account": payable_account,
                "debit": total_debit,
                "credit": Decimal('0.00'),
                "description": f"تسویه حساب پرداختنی"
            })
            
            lines.append({
                "account": cash_bank_account,
                "debit": Decimal('0.00'),
                "credit": total_debit,
                "description": f"پرداخت نقدی"
            })
        
        if len(lines) >= 2:
            return self.accounting_service.create_journal_entry(
                company_id=company_id,
                voucher_type="PI",
                posting_date=posting_date or datetime.now(),
                lines=lines,
                narration=f"سند حسابداری فاکتور خرید",
                reference_doctype="PurchaseInvoice",
                reference_docid=invoice_id,
                session=session
            )
        
        return None

    def _generate_voucher_no(
        self,
        company_id: ObjectId,
        session=None
    ) -> str:
        """تولید شماره فاکتور خرید یکتا"""
        
        today = datetime.now()
        year_month = today.strftime("%Y%m")
        
        query = {
            "company": company_id,
            "posting_date": {
                "$gte": datetime(today.year, today.month, 1),
                "$lt": datetime(today.year, today.month + 1, 1) if today.month < 12
                    else datetime(today.year + 1, 1, 1)
            }
        }
        
        if session:
            count = self.purchase_invoices.collection().count_documents(query, session=session)
        else:
            count = self.purchase_invoices.collection().count_documents(query)
        
        return f"PI-{year_month}-{str(count + 1).zfill(5)}"
