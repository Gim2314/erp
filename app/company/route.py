from renus.core.routing import Router
from renus.core.config import Config
from app.company.controller import CompanyController
from app.extension.codenus.permission.middleware import PermissionMiddleware
from app.extension.codenus.user.middleware import AuthMiddleware

r=Router(subdomain=Config('app').get('admin_subdomain','admin'),
         prefix='api/admin', middlewares=[AuthMiddleware, PermissionMiddleware('admin')])
r.crud('/companies',CompanyController, middlewares=[PermissionMiddleware('companies')])

u=Router(prefix='api/user', middlewares=[AuthMiddleware])

h=Router(prefix='api/home')