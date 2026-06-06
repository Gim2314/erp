"""
Buying Module Models
"""

from datetime import datetime
from typing import List, Optional

from bson import ObjectId
from renus.core.model import ModelBase, ReModel


class PurchaseOrder(ReModel):
    """PurchaseOrder Model"""

    _id: ObjectId
    order_number: str
    supplier: str
    posting_date: str
    items: List[dict] = []
    total_amount: float = 0.0
    docstatus: int = 0
    created_at: datetime
    updated_at: datetime


class PurchaseOrders(ModelBase[PurchaseOrder]):
    collection_name = "purchase_order"
    document_model = PurchaseOrder

    def __init__(self, request):
        super().__init__()
        self.request = request
