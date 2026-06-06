# Renus Framework - Quick Reference

## 🚀 Quick Setup

```python
from renus.core.app import App
from renus.core.routing import Router
from renus.core.request import Request
from renus.core.response import JsonResponse
from renus.core.model import ModelBase

# Define Model
class User(ModelBase):
    collection_name = 'users'
    hidden_fields = ['password']

# Define Controller
class UserController:
    async def index(self, request: Request):
        users = User().select('name', 'email').get()
        return JsonResponse(users)

# Setup Routes
router = Router(prefix='api')
router.crud('/users', UserController)

# Create App
app = App()

# Run: uvicorn main:app --reload
```

---

## 📦 Model Operations

### Basic CRUD
```python
# Create
User().create({'name': 'Ali', 'email': 'ali@test.com'})

# Read
User().where({'_id': id}).first()
User().get()

# Update
User().where({'_id': id}).update({'name': 'Updated'})

# Delete
User().where({'_id': id}).delete()
```

### Query Builder
```python
results = User() \
    .where({'status': 'active'}) \
    .select('name', 'email') \
    .sort('created_at', asc=False) \
    .skip(10) \
    .limit(20) \
    .get()
```

### Advanced
```python
# Aggregation
stats = User().steps() \
    .where({'active': True}) \
    .group({'_id': '$department', 'count': {'$sum': 1}}) \
    .get()

# Batch Operations
User().create_many([{...}, {...}])
User().where({'status': 'old'}).delete(all=True)
```

---

## 🛣️ Routing

```python
# HTTP Methods
router.get('/path', Controller, 'method')
router.post('/path', Controller, 'method')
router.put('/path/{id:oid}', Controller, 'method')
router.delete('/path/{id:oid}', Controller, 'method')

# Auto CRUD
router.crud('/users', UserController)
# GET    /users           → index()
# POST   /users           → store()
# PUT    /users/{id:oid}  → update(id)
# DELETE /users/{id:oid}  → delete(id)

# Parameter Types
{id:oid}    # ObjectId
{id:int}    # Integer
{slug:str}  # String
{path:path} # Full path

# Middleware
router.get('/admin', Controller, 'method',
           middlewares=[AuthMiddleware])

# Caching
router.get('/users', Controller, 'index', cache=300)

# WebSocket
router.ws('/chat', ChatController, 'connect')
```

---

## 🔒 Middleware

```python
class AuthMiddleware:
    def __init__(self, request):
        self.request = request
    
    def __call__(self):
        token = self.request.headers.get('authorization')
        if not token:
            return JsonResponse({'error': 'Unauthorized'}, 401)
        return True  # Pass to next middleware

# Global middleware
app = App(middlewares=[AuthMiddleware])

# Route-specific middleware
router.get('/path', Controller, 'method', 
           middlewares=[AuthMiddleware, RateLimitMiddleware])
```

---

## 📨 Request/Response

### Request
```python
async def handler(request: Request):
    # Properties
    request.method          # 'GET', 'POST'
    request.headers         # dict
    request.cookies         # dict
    request.ip              # IP address
    request.query_params    # dict
    
    # Methods
    await request.body()        # bytes
    await request.form_safe()   # dict with XSS protection
    
    # Route parameters
    request.route['args']       # {id: '...'}
    
    return JsonResponse(data)
```

### Response
```python
# JSON
JsonResponse({'key': 'value'}, status_code)

# HTML
HtmlResponse('<h1>Title</h1>')

# Text
TextResponse('Plain text')

# Redirect
RedirectResponse('/path')

# File
FileResponse('/path/to/file.pdf', filename='doc.pdf')

# Streaming
StreamingResponse(generator(), media_type='text/event-stream')

# With cookies
response = JsonResponse(data)
response.set_cookie('name', 'value', max_age=3600)
response.delete_cookie('name')
```

---

## 🛡️ Security

### XSS Protection
```python
from renus.core.injection import Injection

data = await request.form_safe()  # Automatically protected
# Or manually:
safe_data = Injection().protect(user_input)
```

### Status Codes
```python
from renus.core.status import Status

Status.HTTP_200_OK              # 200
Status.HTTP_201_CREATED         # 201
Status.HTTP_400_BAD_REQUEST     # 400
Status.HTTP_401_UNAUTHORIZED    # 401
Status.HTTP_403_FORBIDDEN       # 403
Status.HTTP_404_NOT_FOUND       # 404
Status.HTTP_500_INTERNAL_SERVER_ERROR  # 500
```

---

## 💾 Caching

```python
from renus.core.cache import Cache

# Manual cache
Cache().put('key', 'value', ttl=3600)
value = Cache().get('key', default='')

# Route caching
router.get('/users', Controller, 'method', cache=300)

# Clear
Cache().reset()
```

---

## 🔌 WebSocket

```python
from renus.core.websockets import WebSocket

class ChatController:
    async def connect(self, ws: WebSocket):
        await ws.accept()
        try:
            while True:
                data = await ws.receive_text()
                await ws.send_text(f"Echo: {data}")
                await ws.send_json({'message': data})
        except:
            await ws.close()
```

---

## ⚙️ Configuration

```python
from renus.core.config import Config

# Access config
host = Config('database').get('host')
port = Config('database').get('port', 27017)

# Config structure
{
    'app': {
        'debug': True,
        'env': 'local'
    },
    'database': {
        'host': '127.0.0.1',
        'port': 27017,
        'name': 'my_db',
        'username': None,
        'password': None
    }
}
```

---

## 🎯 Common Patterns

### Service Layer
```python
class UserService:
    @staticmethod
    def create_user(email, password, name):
        if User().where({'email': email}).first():
            raise Exception('Email exists')
        return User().create({
            'email': email,
            'password': hash_password(password),
            'name': name
        })

# In Controller
class UserController:
    async def store(self, request: Request):
        data = await request.form_safe()
        try:
            user = UserService.create_user(
                data['email'],
                data['password'],
                data['name']
            )
            return JsonResponse(user, 201)
        except Exception as e:
            return JsonResponse({'error': str(e)}, 400)
```

### Validation
```python
async def handler(request: Request):
    data = await request.form_safe()
    
    # Validate
    if not data.get('email'):
        return JsonResponse({'error': 'Email required'}, 400)
    
    if not '@' in data.get('email', ''):
        return JsonResponse({'error': 'Invalid email'}, 400)
    
    # Process
    return JsonResponse(data)
```

### Error Handling
```python
from renus.core.exception import debug_response

try:
    # ... code
except Exception as e:
    status, message = debug_response(e, debug=True)
    return JsonResponse({'error': message}, status)
```

---

## 📝 Model Advanced Features

### Relationships (metro)
```python
class User(ModelBase):
    collection_name = 'users'
    metro = {
        '_id': [
            {'collection': 'posts', 'field': 'user_id'},
            {'collection': 'comments', 'field': 'author_id'}
        ]
    }

# Cascade delete
User().where({'_id': user_id}).delete()
# Automatically deletes all related posts and comments
```

### Visibility
```python
class User(ModelBase):
    hidden_fields = ['password', 'api_key']

# Auto-hidden
users = User().get()  # password and api_key excluded

# Make visible
users = User().make_visible(['password']).get()

# Select fields
users = User().select('name', 'email').get()
```

### Events
```python
class User(ModelBase):
    @staticmethod
    def boot_event(typ, old, new, session):
        if typ == 'create':
            print(f"User created: {new}")
        elif typ == 'update':
            print(f"Updated: {old} → {new}")
        elif typ == 'delete':
            print(f"Deleted: {old}")
```

---

## 🧪 Common Queries

```python
# Active users
User().where({'status': 'active'}).get()

# Users with age >= 18
User().where({'age': {'$gte': 18}}).get()

# Search by name
User().where({'name': {'$regex': 'Ali', '$options': 'i'}}).get()

# Count
total = User().count()
active = User().where({'status': 'active'}).count()

# Distinct
emails = User().distinct('email').get()

# Sort ascending/descending
User().sort('created_at', asc=True).get()

# Pagination
page = 2
per_page = 20
User().skip((page-1)*per_page).limit(per_page).get()
```

---

## 📌 Tips & Tricks

1. **Use `form_safe()`** for automatic XSS protection
2. **Use `where()` before updates/deletes** to avoid accidents
3. **Use `select()` for security** (query only needed fields)
4. **Use Model.cast()** to transform data before returning
5. **Cache expensive queries** with route caching
6. **Use Middleware** for authentication/authorization
7. **Use Service Layer** for business logic
8. **Use boot_event** for audit logs
9. **Use Steps API** for complex aggregations
10. **Test with `form_safe()`** not raw form data
