from datetime import datetime
from typing import List, Optional
from decimal import Decimal

from bson import ObjectId
from renus.core.model import ModelBase, ReModel

from app.extension.codenus.activity.service import ActivityService


class Customer(ReModel):
    """
    مدل مشتری (Customer)
    اطلاعات مشتریان و خریداران کالا/خدمات
    """
    
    _id: ObjectId
    
    # اطلاعات پایه
    customer_code: str  # کد مشتری (منحصر به فرد)
    customer_name: str  # نام مشتری
    customer_name_en: Optional[str] = None
    
    # نوع مشتری
    customer_type: str = "Company"  # Company, Individual, Partnership
    customer_group: Optional[ObjectId] = None  # گروه مشتری
    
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
    receivable_account: Optional[ObjectId] = None  # حساب دریافتنی (بدهکاران)
    sales_account: Optional[ObjectId] = None  # حساب فروش
    advance_account: Optional[ObjectId] = None  # حساب پیش‌دریافت
    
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


class Customers(ModelBase[Customer]):
    collection_name = "customers"
    document_model = Customer
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)


class CustomerGroup(ReModel):
    """گروه مشتریان"""
    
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


class CustomerGroups(ModelBase[CustomerGroup]):
    collection_name = "customer_groups"
    document_model = CustomerGroup
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)


class SalesOrderItem(ReModel):
    """
    سطر سفارش فروش
    """
    
    _id: ObjectId
    
    sales_order: ObjectId  # مرجع به سفارش فروش
    
    item: ObjectId  # کالا
    item_name: Optional[str] = None
    item_code: Optional[str] = None
    description: Optional[str] = None
    
    # مقادیر
    qty: Decimal = Decimal('0.00')  # مقدار
    delivered_qty: Decimal = Decimal('0.00')  # مقدار تحویل داده شده
    returned_qty: Decimal = Decimal('0.00')  # مقدار برگشتی
    
    # قیمت
    rate: Decimal = Decimal('0.00')  # نرخ واحد
    amount: Decimal = Decimal('0.00')  # مبلغ کل
    
    # واحد اندازه‌گیری
    stock_uom: str  # واحد اصلی
    sales_uom: Optional[str] = None  # واحد فروش
    
    # تاریخ تحویل
    schedule_date: Optional[datetime] = None
    expected_delivery_date: Optional[datetime] = None
    
    # انبار
    warehouse: Optional[ObjectId] = None  # انبار مبدأ
    
    # حساب‌های حسابداری
    income_account: Optional[ObjectId] = None  # حساب درآمد
    sales_account: Optional[ObjectId] = None  # حساب فروش
    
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


class SalesOrderItems(ModelBase[SalesOrderItem]):
    collection_name = "sales_order_items"
    document_model = SalesOrderItem
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)
    
    def get_items_by_order(self, order_id: ObjectId) -> list:
        return self.where({"sales_order": order_id}).get()


class SalesOrder(ReModel):
    """
    مدل سفارش فروش (Sales Order)
    سند رسمی سفارش از مشتری
    """
    
    _id: ObjectId
    
    # شماره و نوع
    order_no: str  # شماره سفارش (منحصر به فرد)
    order_type: str = "Standard"  # Standard, Quotation
    
    # مشتری
    customer: ObjectId
    customer_name: Optional[str] = None
    
    # تاریخ
    transaction_date: datetime  # تاریخ سفارش
    posting_date: datetime  # تاریخ ثبت
    delivery_date: Optional[datetime] = None  # تاریخ تحویل مورد انتظار
    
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
    items: List[SalesOrderItem] = []
    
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
    
    # تاییدیه
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    
    # اسناد حسابداری مرتبط
    journal_entry: Optional[ObjectId] = None
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None


class SalesOrders(ModelBase[SalesOrder]):
    collection_name = "sales_orders"
    document_model = SalesOrder
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)
    
    def get_pending_orders(self, customer_id: ObjectId = None, company_id: ObjectId = None) -> list:
        query = {"status": ["$in", ["Submitted", "On Hold"]]}
        if customer_id:
            query["customer"] = customer_id
        if company_id:
            query["company"] = company_id
        return self.where(query).get()


class SalesInvoiceItem(ReModel):
    """
    سطر فاکتور فروش
    """
    
    _id: ObjectId
    
    sales_invoice: ObjectId
    
    item: ObjectId
    item_name: Optional[str] = None
    item_code: Optional[str] = None
    description: Optional[str] = None
    
    # مقادیر
    qty: Decimal = Decimal('0.00')
    delivered_qty: Decimal = Decimal('0.00')
    
    # قیمت
    rate: Decimal = Decimal('0.00')
    amount: Decimal = Decimal('0.00')
    
    # واحد
    stock_uom: str
    sales_uom: Optional[str] = None
    
    # انبار
    warehouse: Optional[ObjectId] = None
    stock_entry: Optional[ObjectId] = None  # مرجع به حواله انبار
    
    # حساب‌های حسابداری
    income_account: Optional[ObjectId] = None
    sales_account: Optional[ObjectId] = None
    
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


class SalesInvoiceItems(ModelBase[SalesInvoiceItem]):
    collection_name = "sales_invoice_items"
    document_model = SalesInvoiceItem
    
    def __init__(self, request) -> None:
        super().__init__()
        self.request = request
    
    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)


class SalesInvoice(ReModel):
    """
    مدل فاکتور فروش (Sales Invoice)
    سند حسابداری فروش که طلب از مشتری را ثبت می‌کند
    """
    
    _id: ObjectId
    
    # شماره و نوع
    invoice_no: str  # شماره فاکتور (منحصر به فرد)
    
    # نوع فاکتور
    invoice_type: str = "Standard"  # Standard, Credit Note, Debit Note
    is_return: bool = False  # آیا برگشتی است؟
    return_against: Optional[ObjectId] = None
    
    # مشتری
    customer: ObjectId
    customer_name: Optional[str] = None
    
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
    items: List[SalesInvoiceItem] = []
    
    # شرایط پرداخت
    payment_terms_template: Optional[ObjectId] = None
    payment_schedule: List[dict] = []
    
    # حساب‌های حسابداری
    debit_to: Optional[ObjectId] = None  # حساب بدهکار (دریافتنی)
    cash_bank_account: Optional[ObjectId] = None  # حساب نقد/بانک (اگر نقدی باشد)
    
    # پروژه و مرکز هزینه
    project: Optional[ObjectId] = None
    cost_center: Optional[ObjectId] = None
    
    # توضیحات
    terms: Optional[str] = None
    remarks: Optional[str] = None
    
    # اسناد مرتبط
    sales_order: Optional[ObjectId] = None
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


class SalesInvoices(ModelBase[SalesInvoice]):
    collection_name = "sales_invoices"
    document_model = SalesInvoice
    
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
