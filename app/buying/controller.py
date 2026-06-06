"""
Buying Module Controller
"""

from renus.core.request import Request
from renus.core.response import JsonResponse

from app.buying.model import PurchaseOrders


class PurchaseOrderController:
    def __init__(self, request: Request) -> None:
        self.request = request
        self.service = None  # TODO: implement service

    def index(self):
        # list purchase orders
        m = PurchaseOrders(self.request)
        return JsonResponse(m.index())

    def store(self):
        # create purchase order
        return JsonResponse({"msg": "not implemented"}, 501)

    def update(self, id):
        return JsonResponse({"msg": "not implemented"}, 501)

    def show(self, id):
        return JsonResponse({"msg": "not implemented"}, 501)

    def delete(self, id):
        return JsonResponse({"msg": "not implemented"}, 501)
