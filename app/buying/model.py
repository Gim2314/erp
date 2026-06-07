from datetime import datetime
from typing import List, Optional
from decimal import Decimal

from bson import ObjectId
from renus.core.model import ModelBase, ReModel

from app.extension.codenus.activity.service import ActivityService


class Supplier(ReModel):
    """
    مدل تامین‌کننده (Supplier)
    اطلاعات فروشندگان و تامین‌کنندگان کالا/خدمات
    """
    
    _id: ObjectId
    
    # اطلاعات پایه
    supplier_code: str  # کد تامین‌کننده (منحصر به فرد)
    supplier_name: str  # نام تامین‌کننده
    supplier_name_en: Optional[str] = None
    
    # نوع تامین‌کننده
    supplier_type: str = "Company"  # Company, Individual, Partnership
    supplier_group: Optional[ObjectId] = None  # گروه تامین‌کننده
    
    # اطلاعات تماس
    email: Optional[str] = None
    phone: Optional[str] = None
    mobile: Optional[str] = None
    fax: Optional[str] = None
    website: Optional[str] = None
    
    # آدرس
    address_line_1: Optional[str] = None
    address_line_2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None
    
    # اطلاعات مالیاتی
    tax_id: Optional[str] = None  # شناسه ملی/کد اقتصادی
    registration_number: Optional[str] = None  # شماره ثبت
    
    # حساب‌های حسابداری مرتبط
    default_currency: Optional[str] = None  # ارز پیش‌فرض
    payment_terms: Optional[ObjectId] = None  # شرایط پرداخت
    credit_limit: Decimal = Decimal('0.00')  # سقف اعتباری
    
    # حساب‌های کل
    payable_account: Optional[ObjectId] = None  # حساب پرداختنی (بستانکاران)
    purchase_account: Optional[ObjectId] = None  # حساب خرید
    advance_account: Optional[ObjectId] = None  # حساب پیش‌پرداخت
    
    # وضعیت
    is_active: bool = True
    is_frozen: bool = False  # آیا مسدود شده است؟
    
    # شرکت
    company: ObjectId
    
    # توضیحات
    description: Optional[str] = None
    
    # اطلاعات تاریخی
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class Suppliers(ModelBase[Supplier]):
    collection_name = "suppliers"
    document_model = Supplier
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)


class SupplierGroup(ReModel):
    """گروه تامین‌کنندگان"""
    
    _id: ObjectId
    
    group_code: str
    group_name: str
    group_name_en: Optional[str] = None
    parent_group: Optional[ObjectId] = None
    level: int = 1
    is_group: bool = False
    
    company: ObjectId
    is_active: bool = True
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class SupplierGroups(ModelBase[SupplierGroup]):
    collection_name = "supplier_groups"
    document_model = SupplierGroup
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)


class PurchaseOrderItem(ReModel):
    """
    سطر سفارش خرید
    """
    
    _id: ObjectId
    
    purchase_order: ObjectId  # مرجع به سفارش خرید
    
    item: ObjectId  # کالا
    item_name: Optional[str] = None
    item_code: Optional[str] = None
    description: Optional[str] = None
    
    # مقادیر
    qty: Decimal = Decimal('0.00')  # مقدار
    received_qty: Decimal = Decimal('0.00')  # مقدار دریافت شده
    rejected_qty: Decimal = Decimal('0.00')  # مقدار رد شده
    returned_qty: Decimal = Decimal('0.00')  # مقدار برگشتی
    
    # قیمت
    rate: Decimal = Decimal('0.00')  # نرخ واحد
    amount: Decimal = Decimal('0.00')  # مبلغ کل
    
    # واحد اندازه‌گیری
    stock_uom: str  # واحد اصلی
    purchase_uom: Optional[str] = None  # واحد خرید
    
    # تاریخ تحویل
    schedule_date: Optional[datetime] = None
    expected_delivery_date: Optional[datetime] = None
    
    # انبار
    warehouse: Optional[ObjectId] = None  # انبار مقصد
    
    # حساب‌های حسابداری
    expense_account: Optional[ObjectId] = None  # حساب هزینه
    purchase_account: Optional[ObjectId] = None  # حساب خرید
    
    # مرکز هزینه
    cost_center: Optional[ObjectId] = None
    
    # مالیات
    tax_rate: Decimal = Decimal('0.00')  # نرخ مالیات
    tax_amount: Decimal = Decimal('0.00')  # مبلغ مالیات
    
    # تخفیف
    discount_percentage: Decimal = Decimal('0.00')
    discount_amount: Decimal = Decimal('0.00')
    
    company: ObjectId
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class PurchaseOrderItems(ModelBase[PurchaseOrderItem]):
    collection_name = "purchase_order_items"
    document_model = PurchaseOrderItem
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)
    
    def get_items_by_order(self, order_id: ObjectId) -> list:
        return self.where({"purchase_order": order_id}).get()


class PurchaseOrder(ReModel):
    """
    مدل سفارش خرید (Purchase Order)
    سند رسمی درخواست خرید از تامین‌کننده
    """
    
    _id: ObjectId
    
    # شماره و نوع
    order_no: str  # شماره سفارش (منحصر به فرد)
    order_type: str = "Standard"  # Standard, Blanket, Subcontract
    
    # تامین‌کننده
    supplier: ObjectId
    supplier_name: Optional[str] = None
    
    # تاریخ
    transaction_date: datetime  # تاریخ سفارش
    posting_date: datetime  # تاریخ ثبت
    schedule_date: Optional[datetime] = None  # تاریخ تحویل مورد انتظار
    
    # وضعیت
    status: str = "Draft"  # Draft, Submitted, On Hold, Completed, Cancelled
    
    # شرکت و انبار
    company: ObjectId
    set_warehouse: Optional[ObjectId] = None  # انبار پیش‌فرض برای تمام سطوح
    
    # ارز و نرخ
    currency: Optional[str] = None
    exchange_rate: Decimal = Decimal('1.00')
    conversion_rate: Decimal = Decimal('1.00')
    
    # مبالغ
    base_total: Decimal = Decimal('0.00')  # مجموع به ارز پایه
    base_net_total: Decimal = Decimal('0.00')  # مجموع خالص
    total_taxes_and_charges: Decimal = Decimal('0.00')  # مجموع مالیات
    total: Decimal = Decimal('0.00')  # مجموع کل
    grand_total: Decimal = Decimal('0.00')  # مجموع نهایی
    rounded_total: Decimal = Decimal('0.00')  # مجموع گرد شده
    
    # تخفیف
    discount_amount: Decimal = Decimal('0.00')
    additional_discount_percentage: Decimal = Decimal('0.00')
    
    # سطوح
    items: List[PurchaseOrderItem] = []
    
    # شرایط پرداخت
    payment_terms_template: Optional[ObjectId] = None
    payment_schedule: List[dict] = []
    
    # حمل و نقل
    shipping_address: Optional[str] = None
    shipping_rule: Optional[ObjectId] = None
    transporter: Optional[ObjectId] = None
    
    # توضیحات
    terms: Optional[str] = None  # شرایط و ضوابط
    remarks: Optional[str] = None  # توضیحات
    
    # اسناد مرتبط
    quotation: Optional[ObjectId] = None  # پیش‌فاکتور مرجع
    material_request: Optional[ObjectId] = None  # درخواست مواد مرجع
    
    # تاییدیه
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    
    # اسناد حسابداری مرتبط
    journal_entry: Optional[ObjectId] = None
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class PurchaseOrders(ModelBase[PurchaseOrder]):
    collection_name = "purchase_orders"
    document_model = PurchaseOrder
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)
    
    def get_pending_orders(self, supplier_id: ObjectId = None, company_id: ObjectId = None) -> list:
        query = {"status": ["$in", ["Submitted", "On Hold"]]}
        if supplier_id:
            query["supplier"] = supplier_id
        if company_id:
            query["company"] = company_id
        return self.where(query).get()


class PurchaseInvoiceItem(ReModel):
    """
    سطر فاکتور خرید
    """
    
    _id: ObjectId
    
    purchase_invoice: ObjectId
    
    item: ObjectId
    item_name: Optional[str] = None
    item_code: Optional[str] = None
    description: Optional[str] = None
    
    # مقادیر
    qty: Decimal = Decimal('0.00')
    received_qty: Decimal = Decimal('0.00')
    rejected_qty: Decimal = Decimal('0.00')
    
    # قیمت
    rate: Decimal = Decimal('0.00')
    amount: Decimal = Decimal('0.00')
    
    # واحد
    stock_uom: str
    purchase_uom: Optional[str] = None
    
    # انبار
    warehouse: Optional[ObjectId] = None
    stock_entry: Optional[ObjectId] = None  # مرجع به حواله انبار
    
    # حساب‌های حسابداری
    expense_account: Optional[ObjectId] = None
    purchase_account: Optional[ObjectId] = None
    
    # مرکز هزینه
    cost_center: Optional[ObjectId] = None
    
    # مالیات
    tax_rate: Decimal = Decimal('0.00')
    tax_amount: Decimal = Decimal('0.00')
    
    # تخفیف
    discount_percentage: Decimal = Decimal('0.00')
    discount_amount: Decimal = Decimal('0.00')
    
    company: ObjectId
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class PurchaseInvoiceItems(ModelBase[PurchaseInvoiceItem]):
    collection_name = "purchase_invoice_items"
    document_model = PurchaseInvoiceItem
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)


class PurchaseInvoice(ReModel):
    """
    مدل فاکتور خرید (Purchase Invoice)
    سند حسابداری خرید که بدهی به تامین‌کننده را ثبت می‌کند
    """
    
    _id: ObjectId
    
    # شماره و نوع
    invoice_no: str  # شماره فاکتور (منحصر به فرد)
    bill_no: Optional[str] = None  # شماره فاکتور تامین‌کننده
    bill_date: Optional[datetime] = None  # تاریخ فاکتور تامین‌کننده
    
    # نوع فاکتور
    invoice_type: str = "Standard"  # Standard, Credit Note, Debit Note
    is_return: bool = False  # آیا برگشتی است؟
    return_against: Optional[ObjectId] = None
    
    # تامین‌کننده
    supplier: ObjectId
    supplier_name: Optional[str] = None
    
    # تاریخ
    transaction_date: datetime
    posting_date: datetime
    due_date: Optional[datetime] = None  # تاریخ سررسید
    
    # وضعیت
    status: str = "Draft"  # Draft, Submitted, Paid, Partly Paid, Overdue, Cancelled
    is_paid: bool = False  # آیا پرداخت شده است؟
    
    # شرکت
    company: ObjectId
    set_warehouse: Optional[ObjectId] = None
    
    # ارز و نرخ
    currency: Optional[str] = None
    exchange_rate: Decimal = Decimal('1.00')
    
    # مبالغ
    base_total: Decimal = Decimal('0.00')
    base_net_total: Decimal = Decimal('0.00')
    total_taxes_and_charges: Decimal = Decimal('0.00')
    total: Decimal = Decimal('0.00')
    grand_total: Decimal = Decimal('0.00')
    rounded_total: Decimal = Decimal('0.00')
    outstanding_amount: Decimal = Decimal('0.00')  # مبلغ معوق
    
    # تخفیف
    discount_amount: Decimal = Decimal('0.00')
    additional_discount_percentage: Decimal = Decimal('0.00')
    
    # سطوح
    items: List[PurchaseInvoiceItem] = []
    
    # شرایط پرداخت
    payment_terms_template: Optional[ObjectId] = None
    payment_schedule: List[dict] = []
    
    # حساب‌های حسابداری
    credit_to: Optional[ObjectId] = None  # حساب بستانکار (پرداختنی)
    cash_bank_account: Optional[ObjectId] = None  # حساب نقد/بانک (اگر نقدی باشد)
    
    # پروژه و مرکز هزینه
    project: Optional[ObjectId] = None
    cost_center: Optional[ObjectId] = None
    
    # توضیحات
    terms: Optional[str] = None
    remarks: Optional[str] = None
    
    # اسناد مرتبط
    purchase_order: Optional[ObjectId] = None
    stock_entry: Optional[ObjectId] = None
    
    # تاییدیه
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    
    # سند حسابداری ایجاد شده
    journal_entry: Optional[ObjectId] = None
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class PurchaseInvoices(ModelBase[PurchaseInvoice]):
    collection_name = "purchase_invoices"
    document_model = PurchaseInvoice
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)
    
    def get_overdue_invoices(self, company_id: ObjectId) -> list:
        from datetime import datetime
        today = datetime.now()
        return self.where({
            "company": company_id,
            "status": "Overdue",
            "due_date": {"$lt": today}
        }).get()


class PaymentEntry(ReModel):
    """
    مدل سند پرداخت (Payment Entry)
    ثبت پرداخت‌ها و دریافت‌های نقدی/بانکی
    """
    
    _id: ObjectId
    
    # شماره و نوع
    payment_no: str
    payment_type: str  # Pay, Receive, Internal Transfer
    
    # طرف حساب
    party_type: str  # Supplier, Customer, Employee
    party: ObjectId  # مرجع به تامین‌کننده/مشتری
    party_name: Optional[str] = None
    
    # تاریخ
    transaction_date: datetime
    posting_date: datetime
    
    # وضعیت
    status: str = "Draft"  # Draft, Submitted, Cancelled
    
    # شرکت و حساب‌ها
    company: ObjectId
    paid_from: ObjectId  # حساب مبدأ (نقد/بانک)
    paid_to: ObjectId  # حساب مقصد (پرداختنی/دریافتنی)
    
    # ارز و مبالغ
    currency: Optional[str] = None
    exchange_rate: Decimal = Decimal('1.00')
    
    paid_amount: Decimal = Decimal('0.00')  # مبلغ پرداختی
    received_amount: Decimal = Decimal('0.00')  # مبلغ دریافتی
    
    base_paid_amount: Decimal = Decimal('0.00')
    base_received_amount: Decimal = Decimal('0.00')
    
    difference_amount: Decimal = Decimal('0.00')  # تفاوت (باید صفر باشد)
    
    # روش پرداخت
    mode_of_payment: Optional[str] = None  # Cash, Cheque, Wire Transfer
    reference_no: Optional[str] = None  # شماره چک/حواله
    reference_date: Optional[datetime] = None
    
    # تخصیص پرداخت
    references: List[dict] = []  # [{reference_doctype: "Purchase Invoice", reference_name: "...", allocated_amount: ...}]
    
    # توضیحات
    remarks: Optional[str] = None
    
    # سند حسابداری
    journal_entry: Optional[ObjectId] = None
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class PaymentEntries(ModelBase[PaymentEntry]):
    collection_name = "payment_entries"
    document_model = PaymentEntry
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)
