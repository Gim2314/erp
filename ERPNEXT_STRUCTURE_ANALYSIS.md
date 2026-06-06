# تحلیل ساختاری ماژول‌های اصلی ERPNext

## 📋 فهرست مطالب
- [Accounts Module](#accounts-module)
- [Buying Module](#buying-module)
- [Selling Module](#selling-module)
- [روابط و Constraints](#روابط-و-constraints)
- [Business Rules](#business-rules)

---

## Accounts Module

### 1️⃣ DocType: Account

#### فیلدهای اصلی

| فیلد | نوع | الزامی | توضیح | Constraints |
|------|------|--------|--------|------------|
| `account_name` | Data | ✅ | نام حساب | یکتا به‌همراه Company |
| `account_number` | Data | ❌ | کد حساب | اختیاری، برای جستجو |
| `is_group` | Check | ❌ | آیا گروه است؟ | دارای فرزند = True |
| `company` | Link → Company | ✅ | شرکت متعلقه | Fetch from parent_account |
| `parent_account` | Link → Account | ✅ | حساب والد | Same Company |
| `root_type` | Select | ❌ | نوع ریشه | مقادیر: Asset, Liability, Income, Expense, Equity |
| `report_type` | Select | ❌ | نوع گزارش | مقادیر: Balance Sheet, Profit and Loss |
| `account_type` | Select | ❌ | نوع حساب | مثال: Bank, Cash, Receivable, Payable, etc. |
| `account_currency` | Link → Currency | ❌ | ارز حساب | فقط اگر `is_group = 0` |
| `tax_rate` | Float | ❌ | نرخ مالیات | برای حساب‌های مالیاتی |
| `freeze_account` | Select | ❌ | قفل حساب | مقادیر: No, Yes |
| `balance_must_be` | Select | ❌ | تراز باید باشد | مقادیر: Debit, Credit |
| `account_category` | Link → Account Category | ❌ | دسته بندی | برای گزارش‌های مالی |
| `disabled` | Check | ❌ | غیرفعال | پنهان در انتخاب‌های جدید |
| `lft` | Int | ❌ | Left (Nested Set) | خودکار، برای درخت |
| `rgt` | Int | ❌ | Right (Nested Set) | خودکار، برای درخت |

#### ویژگی‌های خاص

- **نوع**: Tree Structure (درخت)
- **Submittable**: ❌ نه
- **قابل کپی**: ✅ بله
- **قابل Import**: ✅ بله
- **نسخه پذیری**: ✅ دارای تاریخچه

#### Business Rules

```
1. Account Hierarchy
   - والدین: is_group = 1
   - برگ‌ها: is_group = 0
   - محدودیت: عمق نامحدود

2. Currency Validation
   - تمام حساب‌های فرزند = ارز والد
   - حساب‌های پایه (Leaf): account_currency الزامی
   - انتقال ارز ممنوع

3. Balance Constraints
   - balance_must_be: تصدیق انواع حساب‌ها
   - Bank/Cash → معمولاً Debit
   - Payable → معمولاً Credit

4. Freezing Rules
   - frozen_accounts محدود‌کننده ورودی
   - فقط "Accounts Manager" یا "Frozen Entries" رول
   - تاریخی مسدود شدن قابل تعریف
```

#### Permissions

| Role | Create | Read | Write | Delete | Submit |
|------|--------|------|-------|--------|--------|
| Accounts User | ✅ | ✅ | ✅ | ✅ | - |
| Accounts Manager | ✅ | ✅ | ✅ | ✅ | - |
| Auditor | ❌ | ✅ | ❌ | ❌ | - |
| Sales User | ❌ | ✅ | ❌ | ❌ | - |
| Purchase User | ❌ | ✅ | ❌ | ❌ | - |

---

### 2️⃣ DocType: Cost Center

#### فیلدهای اصلی

| فیلد | نوع | الزامی | توضیح |
|------|------|--------|--------|
| `cost_center_name` | Data | ✅ | نام مرکز هزینه |
| `is_group` | Check | ❌ | گروه بندی |
| `company` | Link → Company | ✅ | شرکت |
| `parent_cost_center` | Link → Cost Center | ❌ | والد |
| `disabled` | Check | ❌ | غیرفعال |

#### ویژگی‌ها
- Tree Structure
- برای تخصیص هزینه‌ها در مستندات

---

### 3️⃣ DocType: Fiscal Year

#### فیلدهای اصلی

| فیلد | نوع | الزامی | توضیح |
|------|------|--------|--------|
| `year` | Data | ✅ | نام سال مالی (مثل: 1402) |
| `year_start_date` | Date | ✅ | تاریخ شروع |
| `year_end_date` | Date | ✅ | تاریخ پایان |
| `company` | Link → Company | ✅ | شرکت |
| `disabled` | Check | ❌ | غیرفعال |

#### Constraints
```
- year_start_date < year_end_date
- بدون تاریخ‌های تداخلی برای یک شرکت
- سال وجود دارد = تاریخ‌های قفل شده
```

---

## Buying Module

### 1️⃣ DocType: Supplier

#### فیلدهای اصلی

| فیلد | نوع | الزامی | توضیح | Constraints |
|------|------|--------|--------|------------|
| `naming_series` | Select | ✅ | سری نام‌گذاری | پیش‌فرض: SUP-.YYYY.- |
| `supplier_name` | Data | ✅ | نام تامین‌کننده | یکتا |
| `supplier_type` | Select | ✅ | نوع | Company, Individual, Partnership |
| `supplier_group` | Link → Supplier Group | ❌ | گروه تامین‌کننده | فقط is_group=0 |
| `country` | Link → Country | ❌ | کشور | برای مخاطبات |
| `tax_id` | Data | ❌ | شناسه مالیاتی | PAN, VAT, GST |
| `tax_category` | Link → Tax Category | ❌ | دسته مالیات | قوانین مالیاتی |
| `tax_withholding_category` | Link → Tax Withholding Category | ❌ | دسته ماخذ (TDS) | - |
| `tax_withholding_group` | Link → Tax Withholding Group | ❌ | گروه ماخذ | - |
| `is_transporter` | Check | ❌ | آیا حمل‌کننده است؟ | برای حواله و Stock Entry |
| `is_internal_supplier` | Check | ❌ | تامین‌کننده داخلی | Inter-company |
| `represents_company` | Link → Company | ❌ | شرکت نمایندگی | وابسته به is_internal_supplier |
| `default_currency` | Link → Currency | ❌ | ارز بیلینگ | - |
| `default_price_list` | Link → Price List | ❌ | لیست قیمت | - |
| `payment_terms` | Link → Payment Terms Template | ❌ | شرایط پرداخت | - |
| `default_bank_account` | Link → Bank Account | ❌ | حساب بانکی | - |
| `on_hold` | Check | ❌ | مسدود | محدود‌کننده تراکنش‌ها |
| `hold_type` | Select | ❌ | نوع مسدودی | All, Invoices, Payments |
| `release_date` | Date | ❌ | تاریخ آزادسازی | - |
| `disabled` | Check | ❌ | غیرفعال | - |
| `is_frozen` | Check | ❌ | قفل شده | جلوگیری از دفاتر |
| `allow_purchase_invoice_creation_without_purchase_order` | Check | ❌ | صورتحساب بدون سفارش | - |
| `allow_purchase_invoice_creation_without_purchase_receipt` | Check | ❌ | صورتحساب بدون رسید | - |
| `supplier_primary_address` | Link → Address | ❌ | آدرس اصلی | - |
| `supplier_primary_contact` | Link → Contact | ❌ | مخاطب اصلی | - |
| `accounts` | Table | ❌ | حساب‌های مختص | Party Account (per-company) |

#### Business Rules

```
1. Internal Supplier
   - is_internal_supplier = 1 → represents_company الزامی
   - شناسه یکتا: represents_company
   - تراکنش‌های میان‌شرکتی

2. Block/Hold Logic
   - on_hold = 1 → محدود کردن تراکنش‌ها
   - hold_type = "All" → تمام تراکنش‌ها
   - hold_type = "Invoices" → فقط صورتحساب
   - release_date: اگر خالی = نامحدود

3. Disabled vs Frozen
   - disabled = غیرفعال (پنهان از انتخاب)
   - is_frozen = قفل (مانع دفاتر جدید)

4. Permissions
   - warn_rfqs: هشدار برای RFQ
   - prevent_rfqs: جلوگیری از RFQ
   - warn_pos: هشدار برای PO
   - prevent_pos: جلوگیری از PO
```

#### Permissions

| Role | Create | Read | Write |
|------|--------|------|-------|
| Purchase User | ❌ | ✅ | ❌ |
| Purchase Manager | ✅ | ✅ | ✅ |
| Purchase Master Manager | ✅ | ✅ | ✅ |
| Stock User | ❌ | ✅ | ❌ |
| Accounts User | ❌ | ✅ | ❌ |

---

### 2️⃣ DocType: Purchase Order

#### فیلدهای اصلی

| فیلد | نوع | الزامی | توضیح | Constraints |
|------|------|--------|--------|------------|
| `naming_series` | Select | ✅ | سری نام‌گذاری | PUR-ORD-.YYYY.- |
| `supplier` | Link → Supplier | ✅ | تامین‌کننده | - |
| `supplier_name` | Data | ✅ | نام (Fetch) | Fetch from supplier |
| `company` | Link → Company | ✅ | شرکت | - |
| `transaction_date` | Date | ✅ | تاریخ | پیش‌فرض: امروز |
| `transaction_time` | Time | ❌ | ساعت | برای Internal Supplier |
| `schedule_date` | Date | ❌ | تاریخ تحویل | - |
| `order_confirmation_no` | Data | ❌ | شماره تایید | فقط بعد Submit |
| `order_confirmation_date` | Date | ❌ | تاریخ تایید | - |
| `amended_from` | Link → Purchase Order | ❌ | اصلاح شده از | برای نسخه اصلاح شده |
| `is_subcontracted` | Check | ❌ | پیمانکاری | - |
| `supplier_warehouse` | Link → Warehouse | ❌ | انبار تامین‌کننده | وابسته به is_subcontracted |
| `currency` | Link → Currency | ✅ | ارز | - |
| `conversion_rate` | Float | ✅ | نرخ تبدیل | - |
| `buying_price_list` | Link → Price List | ❌ | لیست قیمت | - |
| `price_list_currency` | Link → Currency | ❌ | ارز لیست قیمت | Auto-fill |
| `plc_conversion_rate` | Float | ❌ | نرخ لیست قیمت | - |
| `ignore_pricing_rule` | Check | ❌ | نادیده گرفتن قوانین | Permlevel: 1 |
| `cost_center` | Link → Cost Center | ❌ | مرکز هزینه | - |
| `project` | Link → Project | ❌ | پروژه | - |
| `items` | Table | ✅ | کالاها | Purchase Order Item |
| `taxes_and_charges` | Link → Purchase Taxes and Charges Template | ❌ | قالب مالیات | - |
| `taxes` | Table | ❌ | مالیات‌ها | Purchase Taxes and Charges |
| `shipping_rule` | Link → Shipping Rule | ❌ | قانون حمل | - |
| `tax_category` | Link → Tax Category | ❌ | دسته مالیات | - |
| `incoterm` | Link → Incoterm | ❌ | شرط تجاری | مثل FOB, CIF |
| `named_place` | Data | ❌ | مکان نام‌شده | وابسته به incoterm |
| `payment_terms_template` | Link → Payment Terms Template | ❌ | شرایط پرداخت | - |
| `payment_schedule` | Table | ❌ | جدول پرداخت | Auto-fill |
| `discount_amount` | Currency | ❌ | مبلغ تخفیف | - |
| `additional_discount_percentage` | Float | ❌ | درصد تخفیف اضافی | - |
| `grand_total` | Currency | ❌ | جمع کل | Read-only |
| `rounded_total` | Currency | ❌ | جمع‌گردشده | - |
| `rounding_adjustment` | Currency | ❌ | تعدیل گردش | Read-only |
| `status` | Select | ✅ | وضعیت | Draft, On Hold, To Receive and Bill, ... |
| `per_received` | Percent | ❌ | درصد تحویل | Read-only |
| `per_billed` | Percent | ❌ | درصد صورتحساب | Read-only |
| `drop_ship` | Boolean | ❌ | Drop Ship | برای فروش مستقیم |

#### Docstatus States

```
docstatus = 0 → Draft (قابل ویرایش)
docstatus = 1 → Submitted (ثابت، قابل Amendment)
docstatus = 2 → Cancelled (لغو شده)
```

#### Business Rules

```
1. Item Validation
   - items table: الزامی و حداقل 1
   - هر item: item_code + qty الزامی
   - rate: خودکار از لیست قیمت

2. Status Workflow
   Draft → On Hold → To Receive and Bill → Completed
        ↓
        To Receive (بخشی‌تر)
        To Bill (بخشی‌تر)

3. Totals Calculation
   - subtotal = Σ(qty × rate)
   - tax_total = Σ taxes
   - grand_total = subtotal + tax_total - discount
   - rounded_total = ROUND(grand_total)

4. Currency Conversion
   - rate = 1.0 → نیاز به تخصیص
   - plc_conversion_rate: خودکار یا دستی
   - base_* fields: همیشه در ارز شرکت

5. Amendments
   - amended_from: Reference به سند اصلی
   - old docstatus = 2 (cancelled)
   - جدید docstatus = 0 (draft) → 1 (submit)
```

#### Validations

```
1. Supplier Checks
   - supplier.is_frozen = 1 → خطا
   - supplier.on_hold = 1 ∧ hold_type ∈ {All, Invoices} → هشدار/خطا
   - supplier.prevent_pos = 1 → خطا

2. Date Validations
   - transaction_date ≤ schedule_date
   - transaction_date ≤ today (برای doc جدید)

3. Amount Validations
   - grand_total > 0
   - qty > 0 برای هر item

4. Currency Consistency
   - currency: ثابت پس از submit
   - conversion_rate > 0
```

#### Relationships

```
Purchase Order 1 ─── ∞ Purchase Order Item
      │
      ├─ Supplier (Link → Supplier)
      ├─ Company (Link → Company)
      ├─ Payment Schedule (Table → Payment Schedule)
      ├─ Purchase Taxes and Charges (Table)
      └─ Purchase Receipt (Child)
```

#### Permissions

| Role | Create | Read | Write | Submit | Amend | Cancel |
|------|--------|------|-------|--------|-------|--------|
| Purchase User | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Purchase Manager | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

---

### 3️⃣ DocType: Request for Quotation (RFQ)

| فیلد | نوع | توضیح |
|------|------|--------|
| `naming_series` | Select | RFQ-.YYYY.- |
| `supplier` | Link → Supplier | (Multiple) |
| `items` | Table | RFQ Item |
| `status` | Select | Open, Quotation Received, Closed |

---

## Selling Module

### 1️⃣ DocType: Customer

#### فیلدهای اصلی

| فیلد | نوع | الزامی | توضیح | Constraints |
|------|------|--------|--------|------------|
| `naming_series` | Select | ✅ | سری نام‌گذاری | CUST-.YYYY.- |
| `customer_name` | Data | ✅ | نام مشتری | یکتا |
| `customer_type` | Select | ✅ | نوع | Company, Individual, Partnership |
| `gender` | Link → Gender | ❌ | جنسیت | فقط اگر Individual |
| `customer_group` | Link → Customer Group | ❌ | گروه مشتری | فقط is_group=0 |
| `territory` | Link → Territory | ❌ | منطقه | - |
| `country` | Link → Country | ❌ | کشور | - |
| `tax_id` | Data | ❌ | شناسه مالیاتی | - |
| `tax_category` | Link → Tax Category | ❌ | دسته مالیات | - |
| `tax_withholding_category` | Link → Tax Withholding Category | ❌ | دسته ماخذ TCS | - |
| `tax_withholding_group` | Link → Tax Withholding Group | ❌ | گروه ماخذ | - |
| `default_currency` | Link → Currency | ❌ | ارز پیش‌فرض | - |
| `default_price_list` | Link → Price List | ❌ | لیست قیمت | selling=1 |
| `payment_terms` | Link → Payment Terms Template | ❌ | شرایط پرداخت | - |
| `is_internal_customer` | Check | ❌ | مشتری داخلی | Inter-company |
| `represents_company` | Link → Company | ❌ | شرکت نمایندگی | وابسته is_internal_customer |
| `disabled` | Check | ❌ | غیرفعال | - |
| `is_frozen` | Check | ❌ | قفل شده | - |
| `account_manager` | Link → User | ❌ | مدیر حساب | - |
| `loyalty_program` | Link → Loyalty Program | ❌ | برنامه وفاداری | Auto-assign |
| `loyalty_program_tier` | Data | ❌ | سطح برنامه | Read-only |
| `credit_limits` | Table | ❌ | حد اعتبار | Customer Credit Limit |
| `accounts` | Table | ❌ | حساب‌های مختص | Party Account |
| `sales_team` | Table | ❌ | تیم فروش | Sales Team |
| `portal_users` | Table | ❌ | کاربران پورتال | Portal User |
| `so_required` | Check | ❌ | Sales Order الزامی | - |
| `dn_required` | Check | ❌ | Delivery Note الزامی | - |
| `customer_primary_address` | Link → Address | ❌ | آدرس اصلی | - |
| `customer_primary_contact` | Link → Contact | ❌ | مخاطب اصلی | - |

#### Business Rules

```
1. Internal Customer
   - is_internal_customer = 1 → represents_company الزامی
   - represents_company: یکتا
   - companies: جدول Allowed to Transact With

2. Credit Limit
   - credit_limits: جدول مبلغ حد اعتبار
   - outstanding_amount > limit → هشدار/خطا
   - per-company basis

3. Loyalty Program
   - auto-assign اگر matching program
   - loyalty_program_tier: Update on invoice
   - loyalty_points: Accumulate

4. Freezing
   - is_frozen = 1 → جلوگیری از دفاتر جدید
```

#### Permissions

| Role | Create | Read | Write |
|------|--------|------|-------|
| Sales User | ✅ | ✅ | ✅ |
| Sales Manager | ✅ | ✅ | ✅ |
| Sales Master Manager | ✅ | ✅ | ✅ |

---

### 2️⃣ DocType: Sales Order

#### فیلدهای اصلی

| فیلد | نوع | الزامی | توضیح | Constraints |
|------|------|--------|--------|------------|
| `naming_series` | Select | ✅ | سری نام‌گذاری | SAL-ORD-.YYYY.- |
| `customer` | Link → Customer | ✅ | مشتری | - |
| `customer_name` | Data | ✅ | نام (Fetch) | Fetch from customer |
| `company` | Link → Company | ✅ | شرکت | - |
| `order_type` | Select | ✅ | نوع | Sales, Maintenance, Shopping Cart |
| `transaction_date` | Date | ✅ | تاریخ | - |
| `transaction_time` | Time | ❌ | ساعت | برای Internal Customer |
| `delivery_date` | Date | ❌ | تاریخ تحویل | - |
| `po_no` | Data | ❌ | شماره PO مشتری | - |
| `po_date` | Date | ❌ | تاریخ PO | وابسته po_no |
| `currency` | Link → Currency | ✅ | ارز | - |
| `conversion_rate` | Float | ✅ | نرخ تبدیل | - |
| `selling_price_list` | Link → Price List | ✅ | لیست قیمت | - |
| `price_list_currency` | Link → Currency | ✅ | ارز لیست | Auto-fill |
| `plc_conversion_rate` | Float | ✅ | نرخ لیست قیمت | - |
| `ignore_pricing_rule` | Check | ❌ | نادیده گرفتن قوانین | - |
| `cost_center` | Link → Cost Center | ❌ | مرکز هزینه | - |
| `project` | Link → Project | ❌ | پروژه | - |
| `tax_category` | Link → Tax Category | ❌ | دسته مالیات | - |
| `items` | Table | ✅ | کالاها | Sales Order Item |
| `taxes_and_charges` | Link → Sales Taxes and Charges Template | ❌ | قالب مالیات | - |
| `taxes` | Table | ❌ | مالیات‌ها | Sales Taxes and Charges |
| `shipping_rule` | Link → Shipping Rule | ❌ | قانون حمل | - |
| `incoterm` | Link → Incoterm | ❌ | شرط تجاری | - |
| `payment_terms_template` | Link → Payment Terms Template | ❌ | شرایط پرداخت | - |
| `payment_schedule` | Table | ❌ | جدول پرداخت | Auto-fill |
| `coupon_code` | Link → Coupon Code | ❌ | کد کوپن | - |
| `discount_amount` | Currency | ❌ | مبلغ تخفیف | - |
| `additional_discount_percentage` | Float | ❌ | درصد تخفیف | - |
| `apply_discount_on` | Select | ❌ | تخفیف بر | Grand Total, Net Total |
| `grand_total` | Currency | ❌ | جمع کل | Read-only |
| `rounded_total` | Currency | ❌ | جمع‌گردشده | - |
| `packed_items` | Table | ❌ | کالاهای بسته‌شده | Packed Item |
| `skip_delivery_note` | Check | ❌ | Skip Delivery | برای Maintenance |
| `reserve_stock` | Check | ❌ | ذخیره موجودی | On Submit |
| `status` | Select | ✅ | وضعیت | Draft, To Deliver, To Bill, ... |
| `per_delivered` | Percent | ❌ | درصد تحویل | Read-only |
| `per_billed` | Percent | ❌ | درصد صورتحساب | Read-only |
| `delivery_status` | Select | ❌ | وضعیت تحویل | Not Delivered, Fully Delivered, ... |
| `billing_status` | Select | ❌ | وضعیت صورتحساب | Not Billed, Fully Billed, ... |
| `sales_partner` | Link → Sales Partner | ❌ | شریک فروش | - |
| `commission_rate` | Float | ❌ | نرخ کمیسیون | Fetch from sales_partner |
| `total_commission` | Currency | ❌ | کل کمیسیون | Auto-calculate |
| `sales_team` | Table | ❌ | تیم فروش | Sales Team |
| `inter_company_order_reference` | Link → Purchase Order | ❌ | PO میان‌شرکتی | - |
| `customer_address` | Link → Address | ❌ | آدرس مشتری | - |
| `shipping_address_name` | Link → Address | ❌ | آدرس حمل | - |
| `company_address` | Link → Address | ❌ | آدرس شرکت | - |
| `is_internal_customer` | Check | ❌ | مشتری داخلی | Fetch from customer |
| `represents_company` | Link → Company | ❌ | شرکت نمایندگی | Fetch from customer |

#### Status Workflow

```
Draft
  ├─ On Hold
  ├─ To Pay
  ├─ To Deliver and Bill
  ├─ To Bill (After Partial Delivery)
  ├─ To Deliver (After Partial Billing)
  ├─ Completed
  ├─ Cancelled
  └─ Closed
```

#### Business Rules

```
1. Item Management
   - items: الزامی، حداقل 1
   - quantity > 0
   - rate: خودکار یا دستی

2. Delivery Workflow
   - skip_delivery_note = 1 → بدون Delivery Note
   - per_delivered: خودکار از Delivery Notes
   - reserve_stock: ذخیره بر Submit

3. Billing Workflow
   - per_billed: خودکار از Invoices
   - so_required (Customer): تحقق نیاز SO

4. Packing
   - packed_items: Optional
   - برای توضیح بسته‌بندی

5. Commission
   - sales_partner: Optional
   - commission_rate × base_grand_total
   - per sales_team member

6. Totals Calculation
   - subtotal = Σ(qty × rate)
   - tax_total = Σ taxes
   - grand_total = subtotal + tax_total - discount
```

#### Validations

```
1. Customer Checks
   - customer.is_frozen = 1 → خطا
   - customer.disabled = 1 → خطا
   - credit_limit validation

2. Date Validations
   - transaction_date ≤ delivery_date
   - po_date ≤ transaction_date

3. Amount Validations
   - grand_total > 0
   - qty > 0

4. Pricing Validations
   - conversion_rate > 0
   - plc_conversion_rate > 0
```

#### Relationships

```
Sales Order 1 ─── ∞ Sales Order Item
      │
      ├─ Customer (Link → Customer)
      ├─ Company (Link → Company)
      ├─ Delivery Note (Child: Multiple)
      ├─ Sales Invoice (Child: Multiple)
      ├─ Payment Schedule (Table)
      └─ Sales Team (Table)
```

#### Permissions

| Role | Create | Read | Write | Submit | Amend | Cancel |
|------|--------|------|-------|--------|-------|--------|
| Sales User | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Sales Manager | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

---

### 3️⃣ DocType: Quotation

| فیلد | نوع | توضیح |
|------|------|--------|
| `naming_series` | Select | QTN-.YYYY.- |
| `party_name` | Data | نام فروشنده |
| `customer` | Link | - |
| `order_type` | Select | Sales, Maintenance, Shopping Cart |
| `quotation_to` | Select | Customer, Lead |
| `status` | Select | Draft, Open, Quotation Lost, Converted, Cancelled |

---

### 4️⃣ DocType: Sales Invoice

#### ویژگی‌های اصلی

| فیلد | نوع | توضیح |
|------|------|--------|
| `naming_series` | Select | ACC-INV-.YYYY.- |
| `customer` | Link → Customer | - |
| `invoice_date` | Date | تاریخ صدور |
| `due_date` | Date | تاریخ سر‌رسید |
| `items` | Table | Sales Invoice Item |
| `docstatus` | Select | 0=Draft, 1=Submitted, 2=Cancelled |
| `status` | Select | Paid, Unpaid, Overdue, Return |

---

### 5️⃣ DocType: Delivery Note

#### ویژگی‌های اصلی

| فیلد | نوع | توضیح |
|------|------|--------|
| `naming_series` | Select | DN-.YYYY.- |
| `customer` | Link → Customer | - |
| `sales_order` | Link → Sales Order | Reference |
| `posting_date` | Date | - |
| `items` | Table | Delivery Note Item |
| `docstatus` | Select | 0=Draft, 1=Submitted, 2=Cancelled |

---

## روابط و Constraints

### 🔗 روابط اصلی

```
┌─────────────────┐
│    Company      │
└────────┬────────┘
         │
    ┌────┼────┬─────────────────┐
    │    │    │                 │
    ▼    ▼    ▼                 ▼
┌─────────────────┐  ┌──────────────────┐
│    Account      │  │   Fiscal Year    │
│  (Tree)         │  │   (1 per year)   │
│  • is_group     │  │   • year_start   │
│  • parent       │  │   • year_end     │
│  • lft, rgt     │  └──────────────────┘
└────────┬────────┘
         │
    ┌────┴────┐
    │          │
    ▼          ▼
 [Accounts] [Cost Centers]
   (A/C)      (Tree)


┌──────────────────┐        ┌──────────────────┐
│    Supplier      │        │    Customer      │
│  (Master)        │        │   (Master)       │
│  • is_group      │        │  • is_group      │
│  • disabled      │        │  • disabled      │
│  • is_frozen     │        │  • is_frozen     │
└────────┬─────────┘        └────────┬─────────┘
         │                           │
    ┌────┴────┐                  ┌───┴────┐
    │          │                 │        │
    ▼          ▼                 ▼        ▼
[RFQ]    [PO]              [Quotation] [SO]
         │                         │     │
         │                         │     ├─→ [Delivery Note]
         │                         │     │
         ▼                         ▼     ▼
[Purchase Receipt]           [Sales Invoice]

[Purchase Invoice] ←─────────────┤
                                  │
                   [Payment Entry]


[Supplier Group]  ──→ [Supplier] (Link)
[Customer Group]  ──→ [Customer] (Link)
[Territory]       ──→ [Customer] (Link)
```

### 📊 Many-to-Many Relations (Tables)

| والد | جدول | فرزند | توضیح |
|------|-------|--------|--------|
| Supplier | accounts | Party Account | حساب‌های مختص شرکت |
| Supplier | companies | Allowed To Transact With | شرکت‌های مجاز (Internal) |
| Customer | accounts | Party Account | حساب‌های مختص شرکت |
| Customer | companies | Allowed To Transact With | شرکت‌های مجاز (Internal) |
| Customer | credit_limits | Customer Credit Limit | حد اعتبار per-company |
| Customer | sales_team | Sales Team | تیم فروش |
| Purchase Order | items | Purchase Order Item | اقلام سفارش |
| Purchase Order | taxes | Purchase Taxes and Charges | مالیات |
| Purchase Order | payment_schedule | Payment Schedule | برنامه پرداخت |
| Sales Order | items | Sales Order Item | اقلام سفارش |
| Sales Order | taxes | Sales Taxes and Charges | مالیات |
| Sales Order | payment_schedule | Payment Schedule | برنامه پرداخت |
| Sales Order | sales_team | Sales Team | تیم فروش |
| Sales Order | packed_items | Packed Item | بسته‌بندی |

---

## Business Rules

### 1. Docstatus Workflow

```
UNIVERSAL PATTERN:

Draft (0)
  ├─ Edit allowed
  ├─ Delete allowed
  └─ Submit → Submitted

Submitted (1)
  ├─ Edit NOT allowed (except allow_on_submit fields)
  ├─ Delete NOT allowed (only Amend)
  ├─ Amend → Draft (new doc with amended_from)
  └─ Cancel → Cancelled

Cancelled (2)
  ├─ Edit NOT allowed
  ├─ Delete allowed
  └─ No reverse transactions
```

### 2. Hierarchy Validation (Tree Structures)

```
Account (Tree):
  Root ← Parent ← Child ← Leaf
  - is_group = 1: می‌تواند فرزند داشته باشد
  - is_group = 0: برگ است، نمی‌تواند فرزند داشته باشد
  - nested_set: lft, rgt برای جستجوی سریع

Supplier Group (Tree):
  - Similar structure to Account
  - Hierarchy for categorization

Customer Group (Tree):
  - Similar structure to Account
  - Hierarchy for segmentation
```

### 3. Currency Consistency

```
Single Document:
  - currency: تعریف در header
  - rate: تبدیل به ارز شرکت
  - base_* fields: همیشه در ارز شرکت

Account:
  - account_currency: ارز حساب
  - تمام فرزندان = same currency
  - validate_currency_consistency()

Multi-Currency Support:
  - source_currency = transaction currency
  - target_currency = company currency
  - conversion_rate × amount
```

### 4. Amount Calculations

```
Purchase Order / Sales Order:

1. Line Level:
   amount = quantity × rate

2. Subtotal:
   subtotal = Σ amount

3. Taxes:
   tax_amount = subtotal × tax_rate / 100
   OR
   tax_amount = fixed_amount

4. Total Taxes:
   total_tax = Σ tax_amounts

5. Discount:
   discount = subtotal × discount_% / 100
   OR
   discount = fixed_amount

6. Grand Total:
   grand_total = subtotal + total_tax - discount
   (OR by apply_discount_on setting)

7. Rounding:
   if NOT disable_rounded_total:
      rounded_total = ROUND(grand_total, 2)
      rounding_adjustment = rounded_total - grand_total
```

### 5. Status Progression

```
Purchase Order:
  Draft → On Hold → To Receive and Bill → Completed
       ↓
       To Receive (if partial receipt)
       To Bill (if partial invoice)
       Cancelled (anytime)

Sales Order:
  Draft → On Hold → To Deliver and Bill → Completed
       ↓
       To Deliver (if partial delivery)
       To Bill (if partial invoice)
       Cancelled (anytime)

Status = calculated from:
  - per_received, per_billed
  - docstatus
  - child documents status
```

### 6. Freezing & Blocking

```
Supplier:
  - is_frozen = 1 → تمام تراکنش‌های جدید
  - on_hold = 1 ∧ hold_type ∈ {All, Invoices} → صورتحساب
  - on_hold = 1 ∧ hold_type = Payments → پرداخت
  - release_date: تاریخ آزادسازی

Customer:
  - is_frozen = 1 → تمام تراکنش‌های جدید
  - disabled = 1 → hidden from selection
  - credit_limit_exceeded → هشدار یا خطا

Account:
  - freeze_account = Yes → محدود بر دفاتر
```

### 7. Validation Rules

```
Purchase Order:

1. Supplier Validation
   if supplier.is_frozen:
      raise Error("Supplier is frozen")
   
   if supplier.on_hold:
      if hold_type in ["All", "Invoices"]:
         raise Error("Supplier is on hold")
   
   if supplier.prevent_pos:
      raise Error("Cannot create PO for this supplier")

2. Amount Validation
   if grand_total <= 0:
      raise Error("Grand total must be > 0")

3. Date Validation
   if transaction_date > schedule_date:
      raise Error("Transaction date cannot be after schedule date")

4. Item Validation
   if not items:
      raise Error("At least one item is required")
   
   for item in items:
      if not item.item_code:
         raise Error("Item code is required")
      if item.qty <= 0:
         raise Error("Quantity must be > 0")

5. Currency Validation
   if currency not in frappe.get_all("Currency"):
      raise Error("Invalid currency")
   
   if conversion_rate <= 0:
      raise Error("Conversion rate must be > 0")
```

---

## Field Types Reference

| نوع | مثال | توضیح |
|------|------|--------|
| Data | "جان اسمیت" | متن معمولی |
| Link | supplier_name → Supplier | ارجاع به DocType |
| Select | status ∈ {Draft, Submitted} | لیست ثابت |
| Int | qty = 5 | عدد صحیح |
| Float | rate = 12.50 | عدد اعشاری |
| Currency | amount = 1000.00 | مالی |
| Date | 2024-06-06 | تاریخ |
| Time | 14:30:00 | ساعت |
| Check | is_group = 0 or 1 | Boolean |
| Text / Text Editor | description | متن طولانی |
| Table | items (Row) | جدول فرزند |
| Section Break | --- | جدا کننده بصری |
| Column Break | | تقسیم ستون |
| Tab Break | | تب جدید |
| HTML | --- | محتوای HTML |

---

## خلاصه معماری

```
┌─────────────────────────────────────┐
│      ERPNext System Architecture     │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│          Setup Layer                │
├─────────────────────────────────────┤
│ • Company                           │
│ • Fiscal Year                       │
│ • Currency                          │
│ • Country                           │
│ • Territory                         │
│ • Warehouse                         │
└─────────────────────────────────────┘
         │              │
    ┌────┴────┐    ┌────┴────┐
    ▼         ▼    ▼         ▼
┌──────┐  ┌──────┐┌──────┐ ┌──────┐
│Acc.  │  │Cust. ││Supp. │ │Item  │
│      │  │ Grp  ││ Grp  │ │      │
│Master│  │      ││      │ │Master│
└──────┘  └──────┘└──────┘ └──────┘
   │         │       │
   ▼         ▼       ▼
┌──────────────┐  ┌──────────┐
│ Account      │  │ Supplier │  ┌─────────┐
│ Tree         │  │ Master   │  │Customer │
│              │  │          │  │ Master  │
└──────────────┘  └──────────┘  └─────────┘
                       │             │
                  ┌────┴────┐        │
                  ▼         ▼        │
              ┌────────────────┐     │
              │  RFQ   │  PO   │     │
              └────────────────┘     │
                       │             │
                       ▼             ▼
              ┌────────────────┐ ┌────────────────┐
              │  Purch.Receipt │ │   Quotation    │
              └────────────────┘ │   Sales Order  │
                       │         │                │
                       ▼         ▼                ▼
              ┌────────────────┐ ┌────────────────┐
              │ Purch. Invoice │ │Delivery Note   │
              └────────────────┘ │Sales Invoice   │
                       │         │                │
                       │         └────────────────┘
                       │                 │
                       └────────┬────────┘
                                ▼
                       ┌────────────────┐
                       │ Payment Entry  │
                       │ (JV)           │
                       └────────────────┘
```

---

**تاریخ تحلیل**: 2026-06-06
**منبع**: https://github.com/frappe/erpnext (develop branch)
**ورژن**: v15.x
