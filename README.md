# erpMe - Open Source ERP System

> پیاده‌سازی کامل ERPNext بر اساس معماری Renus Framework

## 📋 مقدمه

**erpMe** یک سیستم ERP متن‌باز است که بر روی فریمورک **Renus** و **MongoDB** ساخته شده است. این پروژه تمام قابلیت‌های ERPNext را بدون هیچ تفاوت کارکردی پیاده‌سازی می‌کند.


## 🏗️ معماری

```
erpMe/
├── app/                          # ماژول‌های اصلی
│   ├── company/                  # ماژول شرکت
│   ├── accounts/                 # ماژول حسابداری
│   ├── stock/                    # ماژول موجودی
│   ├── buying/                   # ماژول خریداری
│   ├── selling/                  # ماژول فروش
│   ├── manufacturing/            # ماژول تولید
│   ├── assets/                   # ماژول دارایی‌ها
│   ├── extension/codenus/        # Extensions
│   └── ...
├── config/                       # تنظیمات
├── job/                          # Background Jobs
├── routes/                       # Global Routes
├── main.py                       # Entry Point
└── README.md                     # مستندات
```

## 📦 ماژول‌های پیاده‌سازی‌شد
## 🚀 شروع سریع

### الزامیات

```bash
- Python 3.8+
- MongoDB
- pip
```

### نصب

```bash
# Clone the repository
git clone https://github.com/yourusername/erpMe.git
cd erpMe

# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

### URL‌های اصلی

```
Admin Panel:  http://admin.localhost:8000
API:          http://localhost:8000/api
Dashboard:    http://localhost:8000/desk
```