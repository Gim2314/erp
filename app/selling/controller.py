from bson import ObjectId
from decimal import Decimal
from datetime import datetime

from renus.core.request import Request
from renus.core.response import JsonResponse
from renus.core.validation.validate import Validate, vr

from app.selling.model import (
    Customers, Customer,
    CustomerGroups, CustomerGroup,
    SalesOrders, SalesOrder,
    SalesOrderItems, SalesOrderItem,
    SalesInvoices, SalesInvoice,
    SalesInvoiceItems, SalesInvoiceItem
)
from app.stock.model import Items, Warehouses, StockEntries
from app.accounts.model import Accounts, JournalEntries
from app.extension.codenus.table.model import Table


class CustomerController:
    """کنترلر مدیریت مشتریان"""
    
    def __init__(self, request: Request) -> None:
        self.request = request

    def __inputs(self, id=None):
        return Validate(self.request.inputs).rules(
            {
                "customer_code": [vr.Required, vr.String, vr.MaxLen(50), vr.Unique(Customers(self.request), "customer_code", id)],
                "customer_name": [vr.Required, vr.String, vr.MaxLen(200)],
                "customer_name_en": [vr.String, vr.MaxLen(200)],
                "customer_type": [vr.String, vr.InList(["Company", "Individual", "Partnership"])],
                "customer_group": [vr.ObjectId],
                "email": [vr.Email, vr.MaxLen(100)],
                "phone": [vr.String, vr.MaxLen(20)],
                "mobile": [vr.String, vr.MaxLen(20)],
                "fax": [vr.String, vr.MaxLen(20)],
                "website": [vr.Url, vr.MaxLen(200)],
                "address_line_1": [vr.String, vr.MaxLen(200)],
                "address_line_2": [vr.String, vr.MaxLen(200)],
                "city": [vr.String, vr.MaxLen(100)],
                "state": [vr.String, vr.MaxLen(100)],
                "postal_code": [vr.String, vr.MaxLen(20)],
                "country": [vr.String, vr.MaxLen(100)],
                "tax_id": [vr.String, vr.MaxLen(50)],
                "registration_number": [vr.String, vr.MaxLen(50)],
                "default_currency": [vr.String, vr.MaxLen(10)],
                "payment_terms": [vr.ObjectId],
                "credit_limit": [vr.Decimal],
                "receivable_account": [vr.ObjectId],
                "sales_account": [vr.ObjectId],
                "advance_account": [vr.ObjectId],
                "is_active": [vr.Bool],
                "is_frozen": [vr.Bool],
                "company": [vr.Required, vr.ObjectId],
                "description": [vr.String, vr.MaxLen(1000)]
            }
        )

    def index(self):
        """دریافت لیست مشتریان"""
        m = Table(Customers(self.request))
        m.fields = {
            "_id": {"type": "r-text-input", "formInput": False},
            "customer_code": {"type": "r-text-input", "props": {"rules": ["required"]}},
            "customer_name": {"type": "r-text-input", "props": {"rules": ["required"]}},
            "customer_type": {"type": "r-text-input"},
            "email": {"type": "r-text-input"},
            "phone": {"type": "r-text-input"},
            "is_active": {"type": "r-switch"},
            "updated_at": {"type": "r-time-ago", "formInput": False},
        }
        m.search_fields = ["customer_code", "customer_name", "email"]
        return JsonResponse(m.index())

    def store(self):
        """ایجاد مشتری جدید"""
        data = self.__inputs()
        Customers(self.request).create(data)
        return JsonResponse({"msg": "stored"})

    def update(self, id):
        """بروزرسانی مشتری"""
        data = self.__inputs(id)
        Customers(self.request).where({"_id": id}).update(data)
        return JsonResponse({"msg": "updated"})

    def delete(self, id):
        """حذف مشتری"""
        Customers(self.request).where({"_id": id}).delete()
        return JsonResponse({"msg": "deleted"})

    def show(self, id):
        """دریافت جزئیات مشتری"""
        customer = Customers(self.request).where({"_id": id}).first()
        if not customer:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        return JsonResponse(customer)


class SalesOrderController:
    """کنترلر مدیریت سفارشات فروش"""
    
    def __init__(self, request: Request) -> None:
        self.request = request

    def __inputs(self, id=None):
        return Validate(self.request.inputs).rules(
            {
                "order_no": [vr.Required, vr.String, vr.MaxLen(50), vr.Unique(SalesOrders(self.request), "order_no", id)],
                "order_type": [vr.String, vr.MaxLen(50)],
                "customer": [vr.Required, vr.ObjectId],
                "customer_name": [vr.String, vr.MaxLen(200)],
                "transaction_date": [vr.Required, vr.Date],
                "posting_date": [vr.Required, vr.Date],
                "delivery_date": [vr.Date],
                "status": [vr.String, vr.InList(["Draft", "Submitted", "On Hold", "Completed", "Cancelled"])],
                "company": [vr.Required, vr.ObjectId],
                "set_warehouse": [vr.ObjectId],
                "currency": [vr.String, vr.MaxLen(10)],
                "exchange_rate": [vr.Decimal],
                "items": [vr.Required, vr.List],
                "payment_terms_template": [vr.ObjectId],
                "shipping_address": [vr.String, vr.MaxLen(500)],
                "terms": [vr.String, vr.MaxLen(1000)],
                "remarks": [vr.String, vr.MaxLen(1000)]
            }
        )

    def index(self):
        """دریافت لیست سفارشات فروش"""
        m = Table(SalesOrders(self.request))
        m.fields = {
            "_id": {"type": "r-text-input", "formInput": False},
            "order_no": {"type": "r-text-input", "props": {"rules": ["required"]}},
            "customer": {"type": "r-select"},
            "transaction_date": {"type": "r-date-input"},
            "status": {"type": "r-select", "props": {"options": ["Draft", "Submitted", "On Hold", "Completed", "Cancelled"]}},
            "grand_total": {"type": "r-number-input", "formInput": False},
            "updated_at": {"type": "r-time-ago", "formInput": False},
        }
        m.search_fields = ["order_no", "customer", "status"]
        return JsonResponse(m.index())

    def store(self):
        """ایجاد سفارش فروش جدید"""
        data = self.__inputs()
        
        items = data.get('items', [])
        total = sum(Decimal(str(item.get('amount', 0))) for item in items)
        
        data['base_total'] = total
        data['base_net_total'] = total
        data['total'] = total
        data['grand_total'] = total
        
        order_id = SalesOrders(self.request).create(data)
        
        for item in items:
            item['sales_order'] = order_id
            item['company'] = data['company']
            SalesOrderItems(self.request).create(item)
        
        return JsonResponse({"msg": "stored", "order_id": str(order_id)})

    def update(self, id):
        """بروزرسانی سفارش فروش"""
        data = self.__inputs(id)
        
        order = SalesOrders(self.request).where({"_id": ObjectId(id)}).first()
        if order and order.get('status') != 'Draft':
            return JsonResponse({"msg": "cannot_update_submitted_order", "success": False}, 400)
        
        SalesOrders(self.request).where({"_id": ObjectId(id)}).update(data)
        return JsonResponse({"msg": "updated"})

    def delete(self, id):
        """حذف سفارش فروش"""
        order = SalesOrders(self.request).where({"_id": ObjectId(id)}).first()
        if order and order.get('status') != 'Draft':
            return JsonResponse({"msg": "cannot_delete_submitted_order", "success": False}, 400)
        
        SalesOrderItems(self.request).where({"sales_order": ObjectId(id)}).delete()
        SalesOrders(self.request).where({"_id": ObjectId(id)}).delete()
        return JsonResponse({"msg": "deleted"})

    def show(self, id):
        """دریافت جزئیات سفارش با سطوح"""
        order = SalesOrders(self.request).where({"_id": ObjectId(id)}).first()
        if not order:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        
        items = SalesOrderItems(self.request).where({"sales_order": ObjectId(id)}).get()
        order['items'] = items
        
        return JsonResponse(order)

    def submit(self, id):
        """ثبت نهایی سفارش فروش"""
        order = SalesOrders(self.request).where({"_id": ObjectId(id)}).first()
        if not order:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        
        if order.get('status') != 'Draft':
            return JsonResponse({"msg": "only_draft_can_be_submitted", "success": False}, 400)
        
        SalesOrders(self.request).where({"_id": ObjectId(id)}).update({
            "status": "Submitted",
            "approved_by": self.request.user.get('_id') if hasattr(self.request, 'user') else None,
            "approved_at": datetime.now()
        })
        
        return JsonResponse({"msg": "submitted"})


class SalesInvoiceController:
    """کنترلر مدیریت فاکتورهای فروش"""
    
    def __init__(self, request: Request) -> None:
        self.request = request

    def __inputs(self, id=None):
        return Validate(self.request.inputs).rules(
            {
                "invoice_no": [vr.Required, vr.String, vr.MaxLen(50), vr.Unique(SalesInvoices(self.request), "invoice_no", id)],
                "invoice_type": [vr.String, vr.MaxLen(50)],
                "is_return": [vr.Bool],
                "return_against": [vr.ObjectId],
                "customer": [vr.Required, vr.ObjectId],
                "customer_name": [vr.String, vr.MaxLen(200)],
                "transaction_date": [vr.Required, vr.Date],
                "posting_date": [vr.Required, vr.Date],
                "due_date": [vr.Date],
                "status": [vr.String, vr.InList(["Draft", "Submitted", "Paid", "Partly Paid", "Overdue", "Cancelled"])],
                "is_paid": [vr.Bool],
                "company": [vr.Required, vr.ObjectId],
                "set_warehouse": [vr.ObjectId],
                "currency": [vr.String, vr.MaxLen(10)],
                "exchange_rate": [vr.Decimal],
                "items": [vr.Required, vr.List],
                "debit_to": [vr.ObjectId],
                "cash_bank_account": [vr.ObjectId],
                "project": [vr.ObjectId],
                "cost_center": [vr.ObjectId],
                "terms": [vr.String, vr.MaxLen(1000)],
                "remarks": [vr.String, vr.MaxLen(1000)]
            }
        )

    def index(self):
        """دریافت لیست فاکتورهای فروش"""
        m = Table(SalesInvoices(self.request))
        m.fields = {
            "_id": {"type": "r-text-input", "formInput": False},
            "invoice_no": {"type": "r-text-input", "props": {"rules": ["required"]}},
            "customer": {"type": "r-select"},
            "posting_date": {"type": "r-date-input"},
            "status": {"type": "r-select", "props": {"options": ["Draft", "Submitted", "Paid", "Partly Paid", "Overdue", "Cancelled"]}},
            "grand_total": {"type": "r-number-input", "formInput": False},
            "outstanding_amount": {"type": "r-number-input", "formInput": False},
            "updated_at": {"type": "r-time-ago", "formInput": False},
        }
        m.search_fields = ["invoice_no", "customer", "status"]
        return JsonResponse(m.index())

    def store(self):
        """ایجاد فاکتور فروش جدید - ثبت حسابداری خودکار"""
        data = self.__inputs()
        
        items = data.get('items', [])
        total = sum(Decimal(str(item.get('amount', 0))) for item in items)
        
        data['base_total'] = total
        data['base_net_total'] = total
        data['total'] = total
        data['grand_total'] = total
        data['outstanding_amount'] = total if not data.get('is_paid') else Decimal('0.00')
        
        invoice_id = SalesInvoices(self.request).create(data)
        
        for item in items:
            item['sales_invoice'] = invoice_id
            item['company'] = data['company']
            SalesInvoiceItems(self.request).create(item)
        
        if data.get('is_paid') or data.get('cash_bank_account'):
            self._create_accounting_entry(ObjectId(invoice_id), data)
        
        return JsonResponse({"msg": "stored", "invoice_id": str(invoice_id)})

    def _create_accounting_entry(self, invoice_id, data):
        """ایجاد سند حسابداری برای فاکتور فروش"""
        from app.accounts.model import JournalEntries, JournalEntryLines
        
        customer = Customers(self.request).where({"_id": data['customer']}).first()
        items = SalesInvoiceItems(self.request).where({"sales_invoice": invoice_id}).get()
        
        lines = []
        
        # بدهکار: حساب دریافتنی
        receivable_account = data.get('debit_to') or customer.get('receivable_account')
        if receivable_account:
            lines.append({
                "account": receivable_account,
                "debit": data['grand_total'],
                "credit": Decimal('0.00'),
                "company": data['company'],
                "description": f"فاکتور فروش شماره {data['invoice_no']}"
            })
        
        # بستانکار: حساب درآمد/فروش
        for item in items:
            income_account = item.get('income_account') or customer.get('sales_account')
            if income_account:
                lines.append({
                    "account": income_account,
                    "debit": Decimal('0.00'),
                    "credit": item.get('amount', 0),
                    "company": data['company'],
                    "description": f"فروش کالا: {item.get('item_name', '')}"
                })
        
        if len(lines) >= 2:
            journal_data = {
                "voucher_no": f"SI-{data['invoice_no']}",
                "voucher_type": "SI",
                "posting_date": data['posting_date'],
                "fiscal_year": data.get('fiscal_year'),
                "company": data['company'],
                "status": "Submitted",
                "narration": f"سند حسابداری فاکتور فروش {data['invoice_no']}",
                "lines": lines
            }
            
            entry_id = JournalEntries(self.request).create(journal_data)
            
            SalesInvoices(self.request).where({"_id": invoice_id}).update({
                "journal_entry": entry_id
            })

    def update(self, id):
        """بروزرسانی فاکتور فروش"""
        data = self.__inputs(id)
        
        invoice = SalesInvoices(self.request).where({"_id": ObjectId(id)}).first()
        if invoice and invoice.get('status') != 'Draft':
            return JsonResponse({"msg": "cannot_update_submitted_invoice", "success": False}, 400)
        
        SalesInvoices(self.request).where({"_id": ObjectId(id)}).update(data)
        return JsonResponse({"msg": "updated"})

    def delete(self, id):
        """حذف فاکتور فروش"""
        invoice = SalesInvoices(self.request).where({"_id": ObjectId(id)}).first()
        if invoice and invoice.get('status') != 'Draft':
            return JsonResponse({"msg": "cannot_delete_submitted_invoice", "success": False}, 400)
        
        SalesInvoiceItems(self.request).where({"sales_invoice": ObjectId(id)}).delete()
        SalesInvoices(self.request).where({"_id": ObjectId(id)}).delete()
        return JsonResponse({"msg": "deleted"})

    def show(self, id):
        """دریافت جزئیات فاکتور با سطوح"""
        invoice = SalesInvoices(self.request).where({"_id": ObjectId(id)}).first()
        if not invoice:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        
        items = SalesInvoiceItems(self.request).where({"sales_invoice": ObjectId(id)}).get()
        invoice['items'] = items
        
        return JsonResponse(invoice)

    def submit(self, id):
        """ثبت نهایی فاکتور فروش و ایجاد سند حسابداری"""
        invoice = SalesInvoices(self.request).where({"_id": ObjectId(id)}).first()
        if not invoice:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        
        if invoice.get('status') != 'Draft':
            return JsonResponse({"msg": "only_draft_can_be_submitted", "success": False}, 400)
        
        self._create_accounting_entry(ObjectId(id), invoice)
        
        SalesInvoices(self.request).where({"_id": ObjectId(id)}).update({
            "status": "Submitted"
        })
        
        return JsonResponse({"msg": "submitted"})
