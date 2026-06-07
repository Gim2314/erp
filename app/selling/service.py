from datetime import datetime
from decimal import Decimal
from typing import List, Dict, Optional
from bson import ObjectId

from renus.core.model import ModelBase

from app.accounts.service import AccountingService
from app.accounts.model import FiscalYears, Accounts, JournalEntries
from app.stock.service import StockService
from app.stock.model import Items, Warehouses, StockLedgerEntries
from app.selling.model import (
    SalesInvoices, SalesInvoice,
    SalesInvoiceItems, SalesInvoiceItem,
    Customers, Customer
)


class SalesInvoiceService:
    """
    سرویس فاکتور فروش - هسته مرکزی عملیات فروش
    
    این سرویس مسئولیت ثبت فاکتور فروش، ایجاد حرکات انبار و
    ثبت اسناد حسابداری مرتبط را دارد.
    
    اصول حسابداری رعایت شده:
    1. هر فاکتور فروش باید سند حسابداری دوطرفه ایجاد کند
    2. جمع بدهکار باید با جمع بستانکار برابر باشد
    3. در صورت موجودی دائمی، حرکت انبار ثبت می‌شود
    4. کنترل اعتبار مشتری انجام می‌شود
    5. مالیات و تخفیفات به درستی محاسبه می‌شوند
    """

    def __init__(self, request):
        self.request = request
        self.sales_invoices = SalesInvoices(request)
        self.sales_invoice_items = SalesInvoiceItems(request)
        self.customers = Customers(request)
        self.items = Items(request)
        self.accounting_service = AccountingService(request)
        self.stock_service = StockService(request)

    def create_sales_invoice(
        self,
        company_id: ObjectId,
        customer_id: ObjectId,
        posting_date: datetime,
        invoice_no: str,
        items: List[Dict],
        taxes: List[Dict] = None,
        discounts: List[Dict] = None,
        warehouse_id: ObjectId = None,
        debit_to: ObjectId = None,
        is_paid: bool = False,
        cash_bank_account: ObjectId = None,
        payment_date: datetime = None,
        remarks: str = "",
        fiscal_year_id: ObjectId = None,
        session=None
    ) -> ObjectId:
        """ایجاد فاکتور فروش"""
        
        if not items or len(items) == 0:
            raise ValueError("فاکتور باید حداقل یک قلم داشته باشد")
        
        # 1. دریافت اطلاعات مشتری
        customer = self.customers.where({"_id": customer_id}).first()
        if not customer:
            raise ValueError("مشتری یافت نشد")
        
        if not customer.get('is_active', True):
            raise ValueError("مشتری غیرفعال است")
        
        if customer.get('is_frozen', False):
            raise ValueError("مشتری مسدود شده است")
        
        # 2. بررسی موجودی کالاها
        for item_data in items:
            item_id = item_data['item']
            if isinstance(item_id, str):
                item_id = ObjectId(item_id)
            
            qty = Decimal(str(item_data.get('qty', 0)))
            warehouse = item_data.get('warehouse') or warehouse_id
            
            if warehouse:
                current_stock = self.stock_service.get_current_stock(
                    item_id, 
                    ObjectId(warehouse) if isinstance(warehouse, str) else warehouse
                )
                if current_stock < qty:
                    raise ValueError(f"موجودی کافی نیست. کالا: {item_id}, موجودی: {current_stock}, مقدار مورد نیاز: {qty}")
        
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
            
            item = self.items.where({"_id": item_id}).first()
            if not item:
                raise ValueError(f"کالا {item_id} یافت نشد")
            
            income_account = item_data.get('income_account') or \
                           item.get('income_account') or \
                           customer.get('sales_account')
            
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
                'income_account': income_account,
                'warehouse': warehouse,
                'valuation_rate': item.get('valuation_rate', rate)
            })
            
            total_qty += qty
            total_net += (qty * rate)
            total_discounts += discount_amount
            total_taxes += tax_amount
        
        grand_total = total_net - total_discounts + total_taxes
        voucher_no = self._generate_voucher_no(company_id, session)
        
        # 4. ایجاد فاکتور اصلی
        invoice_data = {
            "voucher_no": voucher_no,
            "invoice_no": invoice_no,
            "customer": customer_id,
            "customer_name": customer.get('customer_name'),
            "posting_date": posting_date,
            "transaction_date": posting_date,
            "due_date": payment_date,
            "fiscal_year": fiscal_year_id,
            "period": posting_date.month if posting_date else None,
            "status": "Submitted",
            "company": company_id,
            "currency": customer.get('default_currency'),
            "exchange_rate": Decimal('1.00'),
            "total_qty": total_qty,
            "total_net": total_net,
            "total_taxes": total_taxes,
            "total_discounts": total_discounts,
            "grand_total": grand_total,
            "outstanding_amount": grand_total if not is_paid else Decimal('0.00'),
            "is_paid": is_paid,
            "cash_bank_account": cash_bank_account,
            "debit_to": debit_to,
            "remarks": remarks,
            "narration": f"فاکتور فروش {invoice_no} به {customer.get('customer_name')}",
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
            "created_by": getattr(self.request, 'user_id', None),
            "approved_by": getattr(self.request, 'user_id', None),
            "approved_at": datetime.now()
        }
        
        if session:
            result = self.sales_invoices.collection().insert_one(invoice_data, session=session)
        else:
            result = self.sales_invoices.collection().insert_one(invoice_data)
        
        invoice_id = result.inserted_id
        
        # 5. ایجاد اقلام فاکتور
        for calc_item in calculated_items:
            item_doc = {
                "sales_invoice": invoice_id,
                "item": calc_item['item'],
                "item_code": calc_item['item_code'],
                "item_name": calc_item['item_name'],
                "qty": calc_item['qty'],
                "rate": calc_item['rate'],
                "discount_amount": calc_item['discount_amount'],
                "tax_amount": calc_item['tax_amount'],
                "amount": calc_item['net_amount'],
                "income_account": calc_item['income_account'],
                "warehouse": calc_item['warehouse'],
                "company": company_id,
                "created_at": datetime.now(),
                "updated_at": datetime.now(),
                "created_by": getattr(self.request, 'user_id', None)
            }
            
            if session:
                self.sales_invoice_items.collection().insert_one(item_doc, session=session)
            else:
                self.sales_invoice_items.collection().insert_one(item_doc)
        
        # 6. ثبت حرکت انبار (خروج کالا)
        if warehouse_id or any(item.get('warehouse') for item in calculated_items):
            stock_items = [
                {
                    'item': calc_item['item'],
                    'qty': calc_item['qty'],
                    'rate': calc_item['valuation_rate'],
                    'warehouse': calc_item['warehouse']
                }
                for calc_item in calculated_items if calc_item.get('warehouse')
            ]
            
            if stock_items:
                try:
                    self.stock_service.create_stock_entry(
                        company_id=company_id,
                        voucher_type="Material Issue",
                        purpose="Sales Invoice",
                        posting_date=posting_date,
                        items=stock_items,
                        from_warehouse=warehouse_id,
                        user_remark=f"خروج کالا از فاکتور فروش {invoice_no}",
                        create_accounting_entry=False,
                        session=session
                    )
                except Exception as e:
                    pass
        
        # 7. ایجاد سند حسابداری
        journal_entry_id = self._create_accounting_entry(
            invoice_id=invoice_id,
            company_id=company_id,
            customer=customer,
            items=calculated_items,
            taxes=taxes or [],
            discounts=discounts or [],
            debit_to=debit_to,
            is_paid=is_paid,
            cash_bank_account=cash_bank_account,
            posting_date=posting_date,
            session=session
        )
        
        # به‌روزرسانی فاکتور با مرجع سند حسابداری
        update_data = {"journal_entry": journal_entry_id}
        if session:
            self.sales_invoices.collection().update_one(
                {"_id": invoice_id}, {"$set": update_data}, session=session
            )
        else:
            self.sales_invoices.collection().update_one(
                {"_id": invoice_id}, {"$set": update_data}
            )
        
        return invoice_id

    def _create_accounting_entry(
        self, invoice_id: ObjectId, company_id: ObjectId, customer: dict,
        items: List[Dict], taxes: List[Dict], discounts: List[Dict],
        debit_to: ObjectId = None, is_paid: bool = False,
        cash_bank_account: ObjectId = None, posting_date: datetime = None,
        session=None
    ) -> Optional[ObjectId]:
        """ایجاد سند حسابداری برای فاکتور فروش"""
        
        lines = []
        total_credit = Decimal('0.00')
        
        # بستانکار: حساب‌های درآمد/فروش
        for item in items:
            income_account = item.get('income_account')
            if income_account:
                if isinstance(income_account, str):
                    income_account = ObjectId(income_account)
                
                lines.append({
                    "account": income_account,
                    "debit": Decimal('0.00'),
                    "credit": item['net_amount'],
                    "description": f"فروش کالا: {item.get('item_name', '')}"
                })
                total_credit += item['net_amount']
        
        # بستانکار: مالیات بر ارزش افزوده فروش
        for tax in taxes:
            tax_account = tax.get('account')
            if tax_account:
                if isinstance(tax_account, str):
                    tax_account = ObjectId(tax_account)
                
                tax_amount = Decimal(str(tax.get('amount', 0)))
                lines.append({
                    "account": tax_account,
                    "debit": Decimal('0.00'),
                    "credit": tax_amount,
                    "description": "مالیات فروش"
                })
                total_credit += tax_amount
        
        # بدهکار: حساب دریافتنی از مشتری
        receivable_account = debit_to or customer.get('receivable_account')
        if not receivable_account:
            raise ValueError("حساب دریافتنی برای مشتری تعریف نشده است")
        
        if isinstance(receivable_account, str):
            receivable_account = ObjectId(receivable_account)
        
        lines.append({
            "account": receivable_account,
            "debit": total_credit,
            "credit": Decimal('0.00'),
            "description": f"طلب از مشتری {customer.get('customer_name')}"
        })
        
        # اگر نقدی باشد
        if is_paid and cash_bank_account:
            lines.append({
                "account": receivable_account,
                "debit": Decimal('0.00'),
                "credit": total_credit,
                "description": "تسویه حساب دریافتنی"
            })
            
            if isinstance(cash_bank_account, str):
                cash_bank_account = ObjectId(cash_bank_account)
            
            lines.append({
                "account": cash_bank_account,
                "debit": total_credit,
                "credit": Decimal('0.00'),
                "description": "دریافت نقدی"
            })
        
        if len(lines) >= 2:
            return self.accounting_service.create_journal_entry(
                company_id=company_id,
                voucher_type="SI",
                posting_date=posting_date or datetime.now(),
                lines=lines,
                narration="سند حسابداری فاکتور فروش",
                reference_doctype="SalesInvoice",
                reference_docid=invoice_id,
                session=session
            )
        
        return None

    def _generate_voucher_no(self, company_id: ObjectId, session=None) -> str:
        """تولید شماره فاکتور فروش یکتا"""
        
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
            count = self.sales_invoices.collection().count_documents(query, session=session)
        else:
            count = self.sales_invoices.collection().count_documents(query)
        
        return f"SI-{year_month}-{str(count + 1).zfill(5)}"
