# Accounts Module - ماژول حسابداری

ماژول حسابداری جامع برای سیستم ERP، شامل مدیریت حساب‌ها، دفتر یومیه، دفتر کل و گزارش‌های مالی.

## ویژگی‌ها

### 1. **مدیریت حساب‌ها (Account)**
- ایجاد و مدیریت حساب‌های مختلف
- ساختار درختی (Tree Structure)
- انواع حساب: دارایی، بدهی، درآمد، هزینه، سرمایه
- منجمد کردن حساب‌ها (Freeze Account)
- موجودی‌های افتتاحی

### 2. **مدیریت مراکز هزینه (Cost Center)**
- ایجاد و مدیریت مراکز هزینه
- ساختار درختی
- تخصیص هزینه‌ها

### 3. **دفتر یومیه (Journal Entry)**
- ایجاد ورودی‌های یومیه
- اعتبار‌سنجی خودکار (تعادل بدهکار/بستانکار)
- وضعیت‌های مختلف: پیش‌نویس، تایید شده، لغو شده
- یادداشت‌های کاربری

### 4. **دفتر کل (General Ledger)**
- ثبت خودکار ورودی‌های GL
- محاسبه موجودی‌های تراکمی
- دفتر حساب برای هر حساب

### 5. **گزارش‌های مالی**
- **میزان آزمایشی** (Trial Balance)
- **ترازنامه** (Balance Sheet)
- **صورت سود و زیان** (Profit & Loss Statement)

## ساختار فایل‌ها

```
app/account/
├── __init__.py              # Export ماژول
├── model.py                 # مدل‌های داده
├── controller.py            # کنترل‌کننده‌های API
├── service.py              # سرویس‌های بیزنس
├── route.py                # تعریف مسیرهای API
├── utils.py                # توابع کمکی
├── tests.py                # تست‌های واحد
└── README.md               # این فایل
```

## مدل‌های داده

### Account (حساب)
```python
{
    "_id": ObjectId,
    "account_name": "نام حساب",
    "account_number": "شماره حساب",
    "account_type": "نوع حساب",
    "root_type": "Asset/Liability/Income/Expense/Equity",
    "is_group": False,
    "parent_account": "ObjectId",
    "company": "شرکت",
    "account_currency": "USD",
    "freeze_account": False,
    "disabled": False,
    "opening_balance": 0.0,
    "accumulated_balance": 0.0,
    "created_at": datetime,
    "updated_at": datetime
}
```

### CostCenter (مرکز هزینه)
```python
{
    "_id": ObjectId,
    "cost_center_name": "نام مرکز هزینه",
    "cost_center_code": "کد مرکز",
    "is_group": False,
    "parent_cost_center": "ObjectId",
    "company": "شرکت",
    "disabled": False,
    "created_at": datetime,
    "updated_at": datetime
}
```

### JournalEntry (یومیه)
```python
{
    "_id": ObjectId,
    "company": "شرکت",
    "posting_date": "2024-01-15",
    "docstatus": 0,  # 0=Draft, 1=Submitted, 2=Cancelled
    "entries": [
        {
            "account": "account_id",
            "debit": 1000,
            "credit": 0,
            "cost_center": "cc_id"
        }
    ],
    "total_debit": 1000,
    "total_credit": 1000,
    "user_remark": "یادداشت",
    "submitted_on": "2024-01-15",
    "cancelled_on": null
}
```

### GLEntry (دفتر کل)
```python
{
    "_id": ObjectId,
    "journal_entry": "je_id",
    "account": "account_id",
    "company": "شرکت",
    "debit": 1000,
    "credit": 0,
    "posting_date": "2024-01-15",
    "cost_center": "cc_id",
    "balance": 1000,
    "docstatus": 1,
    "created_at": datetime
}
```

## API Endpoints

### حساب‌ها (Accounts)

```bash
# CRUD
GET    /api/admin/accounts                    # لیست حساب‌ها
POST   /api/admin/accounts                    # ایجاد حساب
PUT    /api/admin/accounts/{id}               # ویرایش حساب
DELETE /api/admin/accounts/{id}               # حذف حساب
GET    /api/admin/accounts/{id}               # جزئیات حساب

# Custom
GET    /api/admin/accounts/tree/get           # درخت حساب‌ها
GET    /api/admin/accounts/{id}/balance       # موجودی حساب
```

### مراکز هزینه (Cost Centers)

```bash
# CRUD
GET    /api/admin/cost-centers                # لیست مراکز هزینه
POST   /api/admin/cost-centers                # ایجاد مرکز هزینه
PUT    /api/admin/cost-centers/{id}           # ویرایش
DELETE /api/admin/cost-centers/{id}           # حذف

# Custom
GET    /api/admin/cost-centers/tree/get       # درخت مراکز هزینه
```

### دفتر یومیه (Journal Entries)

```bash
# CRUD
GET    /api/admin/journal-entries             # لیست یومیه‌ها
POST   /api/admin/journal-entries             # ایجاد یومیه
PUT    /api/admin/journal-entries/{id}        # ویرایش (فقط Draft)
DELETE /api/admin/journal-entries/{id}        # حذف (فقط Draft)
GET    /api/admin/journal-entries/{id}        # جزئیات

# Custom
POST   /api/admin/journal-entries/{id}/submit # تایید
POST   /api/admin/journal-entries/{id}/cancel # لغو
GET    /api/admin/journal-entries/range/get   # محدوده تاریخی
```

### دفتر کل و گزارش‌ها (General Ledger & Reports)

```bash
# Ledger
GET    /api/admin/ledger/account              # دفتر حساب
GET    /api/admin/ledger/trial-balance        # میزان آزمایشی
GET    /api/admin/ledger/balance-sheet        # ترازنامه
GET    /api/admin/ledger/profit-loss          # سود و زیان
```

## نمونه استفاده

### ایجاد حساب

```python
from app.account.service import AccountService

service = AccountService(request)

account_data = {
    "account_name": "حساب جاری",
    "account_number": "1001",
    "root_type": "asset",
    "company": "ABC Company",
    "account_currency": "USD"
}

account = service.create_account(account_data)
```

### ایجاد یومیه

```python
from app.account.service import JournalEntryService

service = JournalEntryService(request)

je_data = {
    "company": "ABC Company",
    "posting_date": "2024-01-15",
    "entries": [
        {
            "account": "account_id_1",
            "debit": 1000,
            "credit": 0,
            "cost_center": "cc_id_1"
        },
        {
            "account": "account_id_2",
            "debit": 0,
            "credit": 1000,
            "cost_center": "cc_id_1"
        }
    ],
    "user_remark": "پرداخت حقوق"
}

je = service.create_journal_entry(je_data)
```

### دریافت میزان آزمایشی

```python
from app.account.service import GeneralLedgerService

service = GeneralLedgerService(request)

trial_balance = service.get_trial_balance(
    company="ABC Company",
    as_on_date="2024-01-31"
)
```

### دریافت ترازنامه

```python
balance_sheet = service.get_balance_sheet_data(
    company="ABC Company",
    as_on_date="2024-01-31"
)
```

## اعتبار‌سنجی‌ها

### نام حساب
- الزامی
- حداکثر 120 کاراکتر

### تاریخ ثبت
- فرمت: YYYY-MM-DD
- الزامی

### مقادیر مالی
- نامنفی (مگر در موارد خاص)
- حداکثر 999,999,999.99

### تعادل یومیه
- مجموع بدهکار = مجموع بستانکار
- تفاوت مجاز: 0.01

### کد واحد پول
- کد ISO 4217 معتبر
- مثال: USD، EUR، GBP، IRR

## اجازه‌ها (Permissions)

- **accounts_user**: فقط خواندن
- **accounts_manager**: ایجاد، ویرایش، حذف
- **accounts_auditor**: خواندن و دریافت گزارش‌ها

## نکات مهم

1. **حساب‌های منجمد**: یک حساب منجمد شده را نمی‌توان ویرایش کرد
2. **یومیه‌های تایید شده**: فقط یومیه‌های پیش‌نویس را می‌توان ویرایش کرد
3. **حلقه‌های دایره‌ای**: سیستم جلوگیری از ایجاد حلقه‌های دایره‌ای در سلسله‌مراتب می‌کند
4. **موجودی‌های تراکمی**: موجودی‌ها برای هر ورودی محاسبه می‌شوند
5. **گزارش‌های خودکار**: گزارش‌ها بر اساس GL Entries محاسبه می‌شوند

## تست‌ها

برای اجرای تست‌ها:

```bash
python -m pytest app/account/tests.py -v
```

## نیازمندی‌ها

- Python 3.7+
- MongoDB
- Renus Framework
- Pydantic

## مؤلف

تیم توسعه erpMe

## مجوز

MIT License
