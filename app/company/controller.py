from renus.core.request import Request
from app.company.model import Companies
from renus.core.response import JsonResponse
from renus.core.validation.validate import Validate,vr
from app.extension.codenus.table.model import Table

class CompanyController:
    def __init__(self,request:Request) -> None:
        self.request=request

    @property
    def __inputs(self):
        return Validate(self.request.inputs).rules({})

    def index(self):
        """
        Get Company Records
        :method: get
        :return: JsonResponse of CRUD table
        """
        m=Table(Companies(self.request))
        m.fields = {
            '_id': {"type": "r-text-input", "formInput": False},
            'updated_at': {"type": "r-time-ago", "formInput": False},
            'created_at': {"type": "r-date-input", "formInput": False, "sortable": False, }
            }
        m.search_fields = []
        return JsonResponse(m.index())

    def store(self):
        """
        Add new Company Item
        :method: post
        :return: JsonResponse
        """

        Companies(self.request).create(self.__inputs)
        return JsonResponse({'msg': 'stored'})

    def update(self, id):
        """
        Update Company where _id is id
        :method: put
        :param id: Company _id
        :return: JsonResponse
        """

        Companies(self.request).where({'_id': id}).update(self.__inputs)
        return JsonResponse({'msg': 'updated'})

    def delete(self, id):
        """
        Delete Company where _id is id
        :method: delete
        :param id: Company _id
        :return: JsonResponse
        """
        Companies(self.request).where({'_id': id}).delete()
        return JsonResponse({'msg': 'deleted'})
