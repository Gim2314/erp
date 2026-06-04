from datetime import datetime
from bson import ObjectId
from renus.core.model import ModelBase, ReModel
from app.extension.codenus.activity.service import ActivityService

class Account(ReModel):
    _id: ObjectId
    created_at: datetime
    updated_at: datetime


class Accounts(ModelBase[Account]):
    collection_name="account"
    document_model=Account

    def __init__(self, request) -> None:
        super().__init__()
        self.request=request

    def boot_event(self, typ: str, old, new, session=None):
        ActivityService().handle(typ, old, new, self.request, self.collection_name, session)