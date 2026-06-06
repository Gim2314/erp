# تحلیل جامع فریمورک Renus

**نسخه:** 2.6.0 | **زبان:** Python 3.8+ | **لایسنس:** BSD-3-Clause

---

## 1️⃣ ساختار کلی فریمورک

### معمیاری کلی

```
renus/
├── app.py                 # کلاس App - نقطه ورود ASGI
├── core/                  # هسته فریمورک
│   ├── model.py          # ORM MongoDB
│   ├── request.py        # درخواست HTTP
│   ├── response.py       # پاسخ HTTP
│   ├── routing.py        # سیستم مسیریابی
│   ├── middleware.py     # میان‌لایه‌ها
│   ├── cache.py          # کش
│   ├── injection.py      # حفاظت XSS
│   ├── formparsers.py    # پارسر فرم
│   ├── websockets.py     # WebSocket
│   ├── exception.py      # مدیریت خطا
│   └── ... دیگر ماژول‌ها
└── util/                 # ابزارها و کمکی‌ها
```

### مزایای معماری

- **ASGI-based**: قابل‌اجرا بر روی سرورهای ASGI (Uvicorn, Hypercorn)
- **Async/Await**: پشتیبانی کامل عملیات غیرهمزمان
- **Modular**: هر جزء کاملاً مستقل و تعویض‌پذیر
- **Configuration-driven**: تنظیمات متمرکز در فایل config

---

## 2️⃣ سیستم Model (ORM MongoDB)

### اصول طراحی

Renus از **Generic Type** و **Type Hints** استفاده می‌کند:

```python
from renus.core.model import ModelBase

class User(ModelBase):
    collection_name = 'users'
    document_model = dict  # نوع خروجی
    add_time_fields = True  # created_at, updated_at خودکار
    hidden_fields = ['password']  # فیلدهایی که به‌صورت پیش‌فرض نمایش داده نمی‌شوند
    
    metro = {  # روابط بین مجموعه‌ها
        '_id': [{'collection': 'posts', 'field': 'user_id'}]
    }
```

### عملیات پایه‌ای

#### 1. **CRUD عادی**
```python
# Create
user = User()
user.create({'name': 'Ali', 'email': 'ali@test.com'})

# Read
user.where({'_id': ObjectId('...')}).first()
user.where({'status': 'active'}).get()

# Update
user.where({'_id': id}).update({'status': 'inactive'})
user.where({'_id': id}).update_opt({'$inc': {'score': 10}})  # عملیات MongoDB خام

# Delete
user.where({'_id': id}).delete()
user.where({'status': 'inactive'}).delete(all=True)
```

#### 2. **Query Builder متقدم**
```python
# Filtering
results = User().where({'age': {'$gte': 18}}) \
                .where({'status': 'active'}) \
                .get()

# Select/Projection
results = User().select('name', 'email').get()  # فقط این فیلدها
results = User().select({'name': 1, 'email': 1}).get()

# Sorting
results = User().sort('created_at', asc=False).get()
results = User().sort([('name', True), ('created_at', False)]).get()

# Pagination
results = User().skip(10).limit(20).get()

# Distinct
emails = User().distinct('email').get()
```

#### 3. **Aggregation Pipeline** (فریمورک)
```python
user = User()
user.steps() \
    .where({'status': 'active'}) \
    .group({'_id': '$department', 'count': {'$sum': 1}}) \
    .sort('count', asc=False) \
    .get()

# with_relation - Join بین مجموعه‌ها
user.steps() \
    .with_relation('posts', 'user_id', '_id', 'user_posts', single=False) \
    .get()
```

#### 4. **بدون اطلاعات حساس**
```python
# فیلدهای hidden به‌خودکار حذف می‌شوند
results = User().get(police=True)

# برای عدم استفاده از hidden_fields:
results = User().make_visible(['password']).get()
```

### Convertor انواع

```python
# در routing
'{id:oid}'      → ObjectId تبدیل
'{id:int}'      → int تبدیل
'{slug:str}'    → string پیش‌فرض
'{path:path}'   → مسیر کامل (شامل /)
'{active:bool}' → boolean
```

---

## 3️⃣ سیستم Controller و Service

### الگوی General

```python
from renus.core.routing import Router
from renus.core.request import Request
from renus.core.response import JsonResponse
from renus.core.status import Status

class UserController:
    """اختیاری: Request را دریافت کنید"""
    def __init__(self, request: Request = None):
        self.request = request
    
    async def index(self, request: Request):
        """درخواست برای دریافت داده‌ها"""
        users = User().get()
        return JsonResponse({
            'success': True,
            'data': users
        })
    
    async def store(self, request: Request):
        """درخواست برای ایجاد"""
        data = await request.form_safe()  # داده‌های پست
        user = User().create(data)
        return JsonResponse({
            'success': True,
            'data': user
        }, Status.HTTP_201_CREATED)
    
    async def show(self, request: Request, id):
        """نمایش دستاویز واحد"""
        user = User().where({'_id': id}).first()
        if not user:
            return JsonResponse({'error': 'نیافت'}, Status.HTTP_404_NOT_FOUND)
        return JsonResponse(user)
    
    async def update(self, request: Request, id):
        """بروزرسانی"""
        data = await request.form_safe()
        User().where({'_id': id}).update(data)
        return JsonResponse({'success': True})
    
    async def delete(self, request: Request, id):
        """حذف"""
        User().where({'_id': id}).delete()
        return JsonResponse({'success': True})
```

### الگوی Service (منطق کسب و کار)

```python
class UserService:
    """منطق بیزنس جدا از Controller"""
    
    @staticmethod
    def register(email: str, password: str, name: str):
        # Validate
        if User().where({'email': email}).first():
            raise Exception('ایمیل تکراری است')
        
        # Hash password
        hashed = hash_password(password)
        
        # Create
        return User().create({
            'email': email,
            'password': hashed,
            'name': name
        })
    
    @staticmethod
    def authenticate(email: str, password: str):
        user = User().where({'email': email}).first()
        if not user or not verify_password(password, user['password']):
            raise Exception('نام‌کاربری یا رمز نادرست')
        return user

# استفاده در Controller
class AuthController:
    async def register(self, request: Request):
        data = await request.form_safe()
        try:
            user = UserService.register(
                data['email'],
                data['password'],
                data['name']
            )
            return JsonResponse({'success': True, 'user': user})
        except Exception as e:
            return JsonResponse({'error': str(e)}, Status.HTTP_400_BAD_REQUEST)
```

---

## 4️⃣ سیستم Routing و Middleware

### Routing تعریف کردن

```python
from renus.core.routing import Router
from renus.core.status import Status

# ایجاد Router
router = Router(prefix='api')  # prefix خودکار add می‌شود

# HTTP Methods
router.get('/users', UserController, 'index')                    # GET /api/users
router.post('/users', UserController, 'store')                   # POST /api/users
router.put('/users/{id:oid}', UserController, 'update')          # PUT /api/users/{id}
router.delete('/users/{id:oid}', UserController, 'delete')       # DELETE /api/users/{id}

# CRUD خودکار
router.crud('/products', ProductController)
# معادل:
# GET    /products             → ProductController.index()
# POST   /products             → ProductController.store()
# PUT    /products/{id:oid}    → ProductController.update(id)
# DELETE /products/{id:oid}    → ProductController.delete(id)

# MCUD (Mass CRUD - دسته‌ای)
router.mcud('/users', UserController)
# POST   /users     → UserController.m_store()
# PUT    /users     → UserController.m_update()
# DELETE /users     → UserController.m_delete()

# WebSocket
router.ws('/notifications', NotificationController, 'connect')
```

### Middleware

```python
class AuthMiddleware:
    """میان‌لایه احراز هویت"""
    def __init__(self, request):
        self.request = request
    
    def __call__(self):
        token = self.request.headers.get('authorization')
        if not token:
            return JsonResponse(
                {'error': 'عدم احراز هویت'},
                Status.HTTP_401_UNAUTHORIZED
            )
        # تایید token
        user = verify_token(token)
        if not user:
            return JsonResponse({'error': 'توکن نامعتبر'})
        
        # انجام middleware
        return True

class RateLimitMiddleware:
    """محدودیت نرخ درخواست"""
    def __call__(self, request):
        ip = request.ip
        limit = Cache().get(f'rate:{ip}', 0)
        
        if limit > 100:  # 100 درخواست در دقیقه
            return JsonResponse(
                {'error': 'بیش‌ازحد درخواست'},
                Status.HTTP_429_TOO_MANY_REQUESTS
            )
        
        Cache().put(f'rate:{ip}', limit + 1, 60)
        return True

# استفاده میدل‌ویر
router.get('/profile', UserController, 'profile', 
           middlewares=[AuthMiddleware, RateLimitMiddleware])

# یا میدل‌ویر سراسری
from renus.core.app import App
app = App(middlewares=[AuthMiddleware])
```

### Subdomain Routing

```python
# api.example.com
api_router = Router(subdomain='api', prefix='api')
api_router.get('/users', UserController, 'index')

# admin.example.com
admin_router = Router(subdomain='admin', prefix='admin')
admin_router.get('/dashboard', AdminController, 'dashboard')

# www.example.com یا * (پیش‌فرض)
web_router = Router(subdomain='_')  # '_' = هر subdomain
web_router.get('/home', HomeController, 'index')
```

---

## 5️⃣ Request و Response

### Request Properties و Methods

```python
class Request:
    # خصوصیات
    request.method              # 'GET', 'POST', 'PUT', 'DELETE'
    request.headers             # dict - تمام headers
    request.cookies             # dict - تمام cookies
    request.ip                  # IP آدرس کلاینت
    request.user_agent          # User-Agent
    request.subdomain           # subdomain دریافت‌شده
    request.full_path           # مسیر کامل با query string
    request.query_params        # dict - query string parameters
    request.path                # مسیر درخواست
    request.base_path           # URL پایه‌ای (scheme + host)
    
    # روش‌ها
    await request.body()        # bytes خام
    await request.form()        # dict - form data
    await request.form_safe()   # dict - form data + XSS protection
    request.route               # اطلاعات مسیر تطابق‌یافته
    request.state               # store دارای‌کاربر برای داده‌های دلخواه
    
    # مثال
    data = await request.form_safe()
    print(data['username'])     # محافظ‌شده از XSS
```

### Response Types

```python
from renus.core.response import (
    Response, JsonResponse, TextResponse, HtmlResponse,
    RedirectResponse, StreamingResponse, FileResponse,
    PrivateResponse
)
from renus.core.status import Status

# JSON
return JsonResponse({
    'message': 'سلام',
    'status': 'ok'
}, Status.HTTP_200_OK)

# HTML
return HtmlResponse('<h1>سلام</h1>')

# Text
return TextResponse('سلام جهان')

# Redirect
return RedirectResponse('/home')

# File Download
return FileResponse(
    '/path/to/file.pdf',
    filename='document.pdf'
)

# Streaming (Chunked)
async def generate():
    for i in range(100):
        yield f"data: {i}\n"

return StreamingResponse(generate(), media_type='text/event-stream')

# Private Response (توکن‌شده)
return PrivateResponse('/storage/private/file.pdf')

# Custom Headers + Cookies
response = JsonResponse({'data': 'value'})
response.set_cookie('session_id', 'abc123', max_age=3600, httponly=True)
response.delete_cookie('old_cookie')

# Response Headers
response = JsonResponse(
    {'data': 'value'},
    headers={'X-Custom-Header': 'value'}
)
```

---

## 6️⃣ Database Connection و Query Builder

### تنظیم اتصال

```python
# config/database.py یا environment
Config('database').get('host')      # MongoDB host
Config('database').get('port')      # MongoDB port  
Config('database').get('name')      # Database name
Config('database').get('username')  # Username (optional)
Config('database').get('password')  # Password (optional)

# مثال config
{
    'database': {
        'host': 'mongodb://localhost',
        'port': 27017,
        'name': 'my_app',
        'username': None,
        'password': None
    }
}
```

### Query Builder کامل

#### **Chaining Queries**
```python
results = User() \
    .where({'status': 'active'}) \
    .where({'age': {'$gte': 18}}) \
    .select('name', 'email', 'age') \
    .sort('created_at', asc=False) \
    .skip(0) \
    .limit(20) \
    .get()
```

#### **Aggregation Pipeline**
```python
# Complex aggregation
stats = Product().steps() \
    .where({'status': 'active'}) \
    .group({
        '_id': '$category',
        'total_sales': {'$sum': '$price'},
        'avg_price': {'$avg': '$price'},
        'count': {'$sum': 1}
    }) \
    .sort('total_sales', asc=False) \
    .limit(10) \
    .get()

# Lookup (Join)
orders = Order().steps() \
    .with_relation(
        collection='products',
        local_field='product_id',
        forigen_field='_id',
        to='product_details',
        single=True  # single object vs array
    ) \
    .get()
```

#### **Batch Operations**
```python
# Create Many
ids = User().create_many([
    {'name': 'Ali', 'email': 'ali@test.com'},
    {'name': 'Sara', 'email': 'sara@test.com'},
    {'name': 'Reza', 'email': 'reza@test.com'}
])

# Update Many
User().where({'status': 'pending'}).update_many({
    'status': 'active',
    'verified': True
})

# Update with Operators
User().where({'_id': id}).update_opt({
    '$inc': {'score': 10},
    '$push': {'badges': 'expert'}
})

# Delete Many
User().where({'status': 'inactive'}).delete(all=True)
```

#### **Counting**
```python
# Count all
total = User().count()

# Count with filter
active_count = User().where({'status': 'active'}).count()

# Count with skip/limit
limited_count = User().where({'status': 'active'}) \
                      .skip(10) \
                      .limit(20) \
                      .count(skip=True, limit=True)
```

#### **Distinct Values**
```python
# Get unique emails
unique_emails = User().distinct('email').get()

# Get unique with filter
verified_emails = User() \
    .where({'verified': True}) \
    .distinct('email') \
    .get()
```

### Model Events و Hooks

```python
class User(ModelBase):
    collection_name = 'users'
    
    @staticmethod
    def boot_event(typ: str, old, new, session):
        """Fired after CRUD operations"""
        if typ == 'create':
            print(f"کاربر جدید ایجاد شد: {new}")
        
        elif typ == 'update':
            print(f"تغییر: {old} → {new}")
        
        elif typ == 'delete':
            print(f"کاربر حذف شد: {old}")
        
        elif typ == 'create_many':
            print(f"ایجاد دسته‌ای: {new}")
        
        elif typ == 'update_many':
            print(f"بروز رسانی دسته‌ای")
        
        elif typ == 'delete_many':
            print(f"حذف دسته‌ای: {new}")
```

### Model Visibility (Hidden Fields)

```python
class User(ModelBase):
    hidden_fields = ['password', 'api_key', 'secret']

# پنهان کردن:
user = User().get()  # password, api_key, secret حذف می‌شوند

# نمایش موقتی:
user = User().make_visible(['password']).get()

# فقط فیلدهای خاص:
user = User().select('name', 'email').get()
```

---

## 7️⃣ Forms و Input Validation

### Form Parsing

```python
class ContactController:
    async def submit(self, request: Request):
        # Form data parsing
        form_data = await request.form_safe()
        
        # فیلدهای معمول
        name = form_data.get('name')
        email = form_data.get('email')
        message = form_data.get('message')
        
        # File upload
        file = form_data.get('avatar')  # UploadFile object
        if file:
            await file.write(f'/storage/uploads/{file.filename}')
        
        return JsonResponse({'success': True})
```

### XSS Protection (Injection)

```python
from renus.core.injection import Injection

# داده‌های ایمن‌شده
safe_data = Injection().protect({
    'name': '<script>alert("XSS")</script>Ali',
    'bio': '<img src=x onerror="alert(1)">',
    'trusted_html': '<a href="https://example.com">Link</a>'
})

# Result:
# safe_data['name'] = '&lt;script&gt;alert(&quot;XSS&quot;)&lt;/script&gt;Ali'
# safe_data['bio'] = '&lt;img src=x onerror=&quot;alert(1)&quot;&gt;'
# safe_data['trusted_html'] = '&lt;a href=&quot;https://example.com&quot;&gt;Link&lt;/a&gt;'
```

---

## 8️⃣ Caching

```python
from renus.core.cache import Cache

# Save to cache
Cache().put('key', 'value', 3600)  # 3600 seconds

# Get from cache
value = Cache().get('key')

# Get with default
value = Cache().get('key', 'default_value')

# Route caching (خودکار)
router.get('/users', UserController, 'index', cache=300)
# نتیجه برای 5 دقیقه کش می‌شود

# Clear cache
Cache().reset()
```

---

## 9️⃣ WebSocket

```python
from renus.core.websockets import WebSocket

class ChatController:
    async def connect(self, ws: WebSocket):
        """WebSocket Connection"""
        await ws.accept()
        
        try:
            while True:
                data = await ws.receive_text()
                
                # Echo back
                await ws.send_text(f"Echo: {data}")
                
                # Send JSON
                await ws.send_json({
                    'type': 'message',
                    'data': data
                })
        
        except Exception:
            await ws.close()

# Routing
router.ws('/chat', ChatController, 'connect')
```

---

## 🔟 Error Handling

```python
from renus.core.exception import debug_response
from renus.core.response import JsonResponse
from renus.core.status import Status

class App:
    def __init__(self):
        self.debug = True  # Development mode
        self.env = 'local'  # 'local' or 'production'

# Automatic error handling:
try:
    # ... code
except Exception as exc:
    status, message = debug_response(exc, debug=self.debug)
    return JsonResponse({
        'error': message,
        'status': 'error'
    }, status)
```

---

## 1️⃣1️⃣ Project Setup و مثال کامل

```python
# main.py
from renus.core.app import App
from renus.core.routing import Router
from renus.core.request import Request
from renus.core.response import JsonResponse
from renus.core.status import Status

# Controllers
class UserController:
    async def index(self, request: Request):
        users = User().select('name', 'email').get()
        return JsonResponse(users)
    
    async def store(self, request: Request):
        data = await request.form_safe()
        user = User().create(data)
        return JsonResponse(user, Status.HTTP_201_CREATED)

# Routes
router = Router(prefix='api')
router.crud('/users', UserController)

# App
app = App(
    middlewares=[],
    on_startup=[],
    on_shutdown=[]
)

# Run: uvicorn main:app --reload
```

---

## 📋 خلاصه ویژگی‌ها

| ویژگی | توضیح |
|------|--------|
| **ORM** | MongoDB-native with type hints |
| **Routing** | Dynamic, RESTful, with subdomain support |
| **Middleware** | Pipeline-based, chainable |
| **Request** | Full ASGI support, XSS protection |
| **Response** | Multiple formats (JSON, HTML, File, Streaming) |
| **Validation** | XSS injection prevention built-in |
| **Caching** | In-memory, per-route support |
| **WebSocket** | Full support via ASGI |
| **Async** | 100% async/await compatible |

---

## 📚 Dependencies

```
anyio              # Async I/O library
python-multipart  # Form/multipart parsing
pymongo           # MongoDB driver
requests          # HTTP library
setuptools        # Package management
```

**نتیجه‌گیری:** Renus فریمورک سبک و کمتر معمول است برای توسعه API‌های MongoDB-driven مدرن به‌صورت Async.
