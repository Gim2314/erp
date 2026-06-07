from bson import ObjectId
from decimal import Decimal
from datetime import datetime

from renus.core.request import Request
from renus.core.response import JsonResponse
from renus.core.validation.validate import Validate, vr

from app.buying.model import (
    Suppliers, Supplier,
    SupplierGroups, SupplierGroup,
    PurchaseOrders, PurchaseOrder,
    PurchaseOrderItems, PurchaseOrderItem,
    PurchaseInvoices, PurchaseInvoice,
    PurchaseInvoiceItems, PurchaseInvoiceItem,
    PaymentEntries, PaymentEntry
)
from app.stock.model import Items, Warehouses, StockEntries
from app.accounts.model import Accounts, JournalEntries
from app.extension.codenus.table.model import Table


class SupplierController:
    """کنترلر مدیریت تامین‌کنندگان"""
    
    def __init__(self, request: Request) -> None:
        self.request = request

    def __inputs(self, id=None):
        return Validate(self.request.inputs).rules(
            {
                "supplier_code": [vr.Required, vr.String, vr.MaxLen(50), vr.Unique(Suppliers(self.request), "supplier_code", id)],
                "supplier_name": [vr.Required, vr.String, vr.MaxLen(200)],
                "supplier_name_en": [vr.String, vr.MaxLen(200)],
                "supplier_type": [vr.String, vr.InList(["Company", "Individual", "Partnership"])],
                "supplier_group": [vr.ObjectId],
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
                "payable_account": [vr.ObjectId],
                "purchase_account": [vr.ObjectId],
                "advance_account": [vr.ObjectId],
                "is_active": [vr.Bool],
                "is_frozen": [vr.Bool],
                "company": [vr.Required, vr.ObjectId],
                "description": [vr.String, vr.MaxLen(1000)]
            }
        )

    def index(self):
        """دریافت لیست تامین‌کنندگان"""
        m = Table(Suppliers(self.request))
        m.fields = {
            "_id": {"type": "r-text-input", "formInput": False},
            "supplier_code": {"type": "r-text-input", "props": {"rules": ["required"]}},
            "supplier_name": {"type": "r-text-input", "props": {"rules": ["required"]}},
            "supplier_type": {"type": "r-text-input"},
            "email": {"type": "r-text-input"},
            "phone": {"type": "r-text-input"},
            "is_active": {"type": "r-switch"},
            "updated_at": {"type": "r-time-ago", "formInput": False},
        }
        m.search_fields = ["supplier_code", "supplier_name", "email"]
        return JsonResponse(m.index())

    def store(self):
        """ایجاد تامین‌کننده جدید"""
        data = self.__inputs()
        Suppliers(self.request).create(data)
        return JsonResponse({"msg": "stored"})

    def update(self, id):
        """بروزرسانی تامین‌کننده"""
        data = self.__inputs(id)
        Suppliers(self.request).where({"_id": id}).update(data)
        return JsonResponse({"msg": "updated"})

    def delete(self, id):
        """حذف تامین‌کننده"""
        Suppliers(self.request).where({"_id": id}).delete()
        return JsonResponse({"msg": "deleted"})

    def show(self, id):
        """دریافت جزئیات تامین‌کننده"""
        supplier = Suppliers(self.request).where({"_id": id}).first()
        if not supplier:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        return JsonResponse(supplier)


class PurchaseOrderController:
    """کنترلر مدیریت سفارشات خرید"""
    
    def __init__(self, request: Request) -> None:
        self.request = request

    def __inputs(self, id=None):
        return Validate(self.request.inputs).rules(
            {
                "order_no": [vr.Required, vr.String, vr.MaxLen(50), vr.Unique(PurchaseOrders(self.request), "order_no", id)],
                "order_type": [vr.String, vr.MaxLen(50)],
                "supplier": [vr.Required, vr.ObjectId],
                "supplier_name": [vr.String, vr.MaxLen(200)],
                "transaction_date": [vr.Required, vr.Date],
                "posting_date": [vr.Required, vr.Date],
                "schedule_date": [vr.Date],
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
        """دریافت لیست سفارشات خرید"""
        m = Table(PurchaseOrders(self.request))
        m.fields = {
            "_id": {"type": "r-text-input", "formInput": False},
            "order_no": {"type": "r-text-input", "props": {"rules": ["required"]}},
            "supplier": {"type": "r-select"},
            "transaction_date": {"type": "r-date-input"},
            "status": {"type": "r-select", "props": {"options": ["Draft", "Submitted", "On Hold", "Completed", "Cancelled"]}},
            "grand_total": {"type": "r-number-input", "formInput": False},
            "updated_at": {"type": "r-time-ago", "formInput": False},
        }
        m.search_fields = ["order_no", "supplier", "status"]
        return JsonResponse(m.index())

    def store(self):
        """ایجاد سفارش خرید جدید"""
        data = self.__inputs()
        
        # محاسبه مبالغ
        items = data.get('items', [])
        total = sum(Decimal(str(item.get('amount', 0))) for item in items)
        
        data['base_total'] = total
        data['base_net_total'] = total
        data['total'] = total
        data['grand_total'] = total
        
        # ایجاد سند اصلی
        order_id = PurchaseOrders(self.request).create(data)
        
        # ایجاد سطوح
        for item in items:
            item['purchase_order'] = order_id
            item['company'] = data['company']
            PurchaseOrderItems(self.request).create(item)
        
        return JsonResponse({"msg": "stored", "order_id": str(order_id)})

    def update(self, id):
        """بروزرسانی سفارش خرید"""
        data = self.__inputs(id)
        
        order = PurchaseOrders(self.request).where({"_id": ObjectId(id)}).first()
        if order and order.get('status') != 'Draft':
            return JsonResponse({"msg": "cannot_update_submitted_order", "success": False}, 400)
        
        PurchaseOrders(self.request).where({"_id": ObjectId(id)}).update(data)
        return JsonResponse({"msg": "updated"})

    def delete(self, id):
        """حذف سفارش خرید"""
        order = PurchaseOrders(self.request).where({"_id": ObjectId(id)}).first()
        if order and order.get('status') != 'Draft':
            return JsonResponse({"msg": "cannot_delete_submitted_order", "success": False}, 400)
        
        PurchaseOrderItems(self.request).where({"purchase_order": ObjectId(id)}).delete()
        PurchaseOrders(self.request).where({"_id": ObjectId(id)}).delete()
        return JsonResponse({"msg": "deleted"})

    def show(self, id):
        """دریافت جزئیات سفارش با سطوح"""
        order = PurchaseOrders(self.request).where({"_id": ObjectId(id)}).first()
        if not order:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        
        items = PurchaseOrderItems(self.request).where({"purchase_order": ObjectId(id)}).get()
        order['items'] = items
        
        return JsonResponse(order)

    def submit(self, id):
        """ثبت نهایی سفارش خرید"""
        order = PurchaseOrders(self.request).where({"_id": ObjectId(id)}).first()
        if not order:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        
        if order.get('status') != 'Draft':
            return JsonResponse({"msg": "only_draft_can_be_submitted", "success": False}, 400)
        
        PurchaseOrders(self.request).where({"_id": ObjectId(id)}).update({
            "status": "Submitted",
            "approved_by": self.request.user.get('_id') if hasattr(self.request, 'user') else None,
            "approved_at": datetime.now()
        })
        
        return JsonResponse({"msg": "submitted"})


class PurchaseInvoiceController:
    """کنترلر مدیریت فاکتورهای خرید"""
    
    def __init__(self, request: Request) -> None:
        self.request = request

    def __inputs(self, id=None):
        return Validate(self.request.inputs).rules(
            {
                "invoice_no": [vr.Required, vr.String, vr.MaxLen(50), vr.Unique(PurchaseInvoices(self.request), "invoice_no", id)],
                "bill_no": [vr.String, vr.MaxLen(50)],
                "bill_date": [vr.Date],
                "invoice_type": [vr.String, vr.MaxLen(50)],
                "is_return": [vr.Bool],
                "return_against": [vr.ObjectId],
                "supplier": [vr.Required, vr.ObjectId],
                "supplier_name": [vr.String, vr.MaxLen(200)],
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
                "credit_to": [vr.ObjectId],
                "cash_bank_account": [vr.ObjectId],
                "project": [vr.ObjectId],
                "cost_center": [vr.ObjectId],
                "terms": [vr.String, vr.MaxLen(1000)],
                "remarks": [vr.String, vr.MaxLen(1000)]
            }
        )

    def index(self):
        """دریافت لیست فاکتورهای خرید"""
        m = Table(PurchaseInvoices(self.request))
        m.fields = {
            "_id": {"type": "r-text-input", "formInput": False},
            "invoice_no": {"type": "r-text-input", "props": {"rules": ["required"]}},
            "supplier": {"type": "r-select"},
            "posting_date": {"type": "r-date-input"},
            "status": {"type": "r-select", "props": {"options": ["Draft", "Submitted", "Paid", "Partly Paid", "Overdue", "Cancelled"]}},
            "grand_total": {"type": "r-number-input", "formInput": False},
            "outstanding_amount": {"type": "r-number-input", "formInput": False},
            "updated_at": {"type": "r-time-ago", "formInput": False},
        }
        m.search_fields = ["invoice_no", "supplier", "status"]
        return JsonResponse(m.index())

    def store(self):
        """ایجاد فاکتور خرید جدید - ثبت حسابداری خودکار"""
        data = self.__inputs()
        
        # محاسبه مبالغ
        items = data.get('items', [])
        total = sum(Decimal(str(item.get('amount', 0))) for item in items)
        
        data['base_total'] = total
        data['base_net_total'] = total
        data['total'] = total
        data['grand_total'] = total
        data['outstanding_amount'] = total if not data.get('is_paid') else Decimal('0.00')
        
        # ایجاد سند اصلی
        invoice_id = PurchaseInvoices(self.request).create(data)
        
        # ایجاد سطوح
        for item in items:
            item['purchase_invoice'] = invoice_id
            item['company'] = data['company']
            PurchaseInvoiceItems(self.request).create(item)
        
        # اگر نقدی باشد یا حساب مشخص شده باشد، سند حسابداری ایجاد کن
        if data.get('is_paid') or data.get('cash_bank_account'):
            self._create_accounting_entry(ObjectId(invoice_id), data)
        
        return JsonResponse({"msg": "stored", "invoice_id": str(invoice_id)})

    def _create_accounting_entry(self, invoice_id, data):
        """ایجاد سند حسابداری برای فاکتور خرید"""
        from app.accounts.model import JournalEntries, JournalEntryLines
        
        # دریافت حساب‌ها از تامین‌کننده و کالاها
        supplier = Suppliers(self.request).where({"_id": data['supplier']}).first()
        items = PurchaseInvoiceItems(self.request).where({"purchase_invoice": invoice_id}).get()
        
        lines = []
        
        # بدهکار: حساب هزینه/خرید
        for item in items:
            expense_account = item.get('expense_account') or supplier.get('purchase_account')
            if expense_account:
                lines.append({
                    "account": expense_account,
                    "debit": item.get('amount', 0),
                    "credit": Decimal('0.00'),
                    "company": data['company'],
                    "description": f"خرید کالا: {item.get('item_name', '')}"
                })
        
        # بستانکار: حساب پرداختنی
        payable_account = data.get('credit_to') or supplier.get('payable_account')
        if payable_account:
            lines.append({
                "account": payable_account,
                "debit": Decimal('0.00'),
                "credit": data['grand_total'],
                "company": data['company'],
                "description": f"فاکتور خرید شماره {data['invoice_no']}"
            })
        
        # اگر نقدی باشد
        if data.get('is_paid') and data.get('cash_bank_account'):
            # معکوس کردن: بدهکار به پرداختنی، بستانکار از بانک
            pass  # نیاز به منطق پیچیده‌تر دارد
        
        if len(lines) >= 2:
            # ایجاد سند حسابداری
            journal_data = {
                "voucher_no": f"PI-{data['invoice_no']}",
                "voucher_type": "PI",
                "posting_date": data['posting_date'],
                "fiscal_year": data.get('fiscal_year'),
                "company": data['company'],
                "status": "Submitted",
                "narration": f"سند حسابداری فاکتور خرید {data['invoice_no']}",
                "lines": lines
            }
            
            entry_id = JournalEntries(self.request).create(journal_data)
            
            # بروزرسانی فاکتور با مرجع به سند حسابداری
            PurchaseInvoices(self.request).where({"_id": invoice_id}).update({
                "journal_entry": entry_id
            })

    def update(self, id):
        """بروزرسانی فاکتور خرید"""
        data = self.__inputs(id)
        
        invoice = PurchaseInvoices(self.request).where({"_id": ObjectId(id)}).first()
        if invoice and invoice.get('status') != 'Draft':
            return JsonResponse({"msg": "cannot_update_submitted_invoice", "success": False}, 400)
        
        PurchaseInvoices(self.request).where({"_id": ObjectId(id)}).update(data)
        return JsonResponse({"msg": "updated"})

    def delete(self, id):
        """حذف فاکتور خرید"""
        invoice = PurchaseInvoices(self.request).where({"_id": ObjectId(id)}).first()
        if invoice and invoice.get('status') != 'Draft':
            return JsonResponse({"msg": "cannot_delete_submitted_invoice", "success": False}, 400)
        
        PurchaseInvoiceItems(self.request).where({"purchase_invoice": ObjectId(id)}).delete()
        PurchaseInvoices(self.request).where({"_id": ObjectId(id)}).delete()
        return JsonResponse({"msg": "deleted"})

    def show(self, id):
        """دریافت جزئیات فاکتور با سطوح"""
        invoice = PurchaseInvoices(self.request).where({"_id": ObjectId(id)}).first()
        if not invoice:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        
        items = PurchaseInvoiceItems(self.request).where({"purchase_invoice": ObjectId(id)}).get()
        invoice['items'] = items
        
        return JsonResponse(invoice)

    def submit(self, id):
        """ثبت نهایی فاکتور خرید و ایجاد سند حسابداری"""
        invoice = PurchaseInvoices(self.request).where({"_id": ObjectId(id)}).first()
        if not invoice:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        
        if invoice.get('status') != 'Draft':
            return JsonResponse({"msg": "only_draft_can_be_submitted", "success": False}, 400)
        
        # ایجاد سند حسابداری
        self._create_accounting_entry(ObjectId(id), invoice)
        
        PurchaseInvoices(self.request).where({"_id": ObjectId(id)}).update({
            "status": "Submitted"
        })
        
        return JsonResponse({"msg": "submitted"})
