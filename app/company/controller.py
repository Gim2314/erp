from bson import ObjectId
from renus.core.request import Request
from renus.core.response import JsonResponse
from renus.core.validation.validate import Validate, vr

from app.company.model import Companies
from app.extension.codenus.table.model import Table


class CompanyController:
    def __init__(self, request: Request) -> None:
        self.request = request


    def __inputs(self,id=None):
        return Validate(self.request.inputs).rules(
            {
                "company_name": [vr.Required,vr.String,vr.MaxLen(50)],
                "abbr": [vr.Required,vr.String,vr.MaxLen(20),vr.Unique(Companies(self.request),"abbr",id)],
                "company_type": [vr.String,vr.MaxLen(50)],
                "phone": [vr.String,vr.MaxLen(50)],
                "fax": [vr.String,vr.MaxLen(50)],
                "email": [vr.String,vr.MaxLen(50),vr.Email()],
                "website": [vr.String,vr.MaxLen(50)],
                "address_line_1": [vr.String,vr.MaxLen(200)],
                "address_line_2": [vr.String,vr.MaxLen(200)],
                "city": [vr.String,vr.MaxLen(50)],
                "state": [vr.String,vr.MaxLen(50)],
                "postal_code": [vr.String,vr.MaxLen(50)],
                "country": [vr.String,vr.MaxLen(50)],
                "default_currency": [vr.String,vr.MaxLen(50)],
                "cost_center": [vr.String,vr.MaxLen(50)],
                "default_finance_book": [vr.String,vr.MaxLen(50)],
                "enable_perpetual_inventory": [vr.Bool],
                "accounting_year_start": [vr.String,vr.MaxLen(50)],
                "accounting_year_end": [vr.String,vr.MaxLen(50)],
                "tax_id": [vr.String,vr.MaxLen(50)],
                "registration_number": [vr.String,vr.MaxLen(50)],
                "description": [vr.String,vr.MaxLen(50)],
                "is_active": [vr.Bool]
            }
        )

    def index(self):
        """
        دریافت لیست تمام Company Records
        :method: GET
        :return: JsonResponse of CRUD table
        """
        m = Table(Companies(self.request))
        m.fields = {
            "_id": {"type": "r-text-input", "formInput": False},
            "company_name": {
                "type": "r-text-input",
                "props":{"rules":['required',"max_len:50"]}
            },
            "abbr": {
                "type": "r-text-input",
                "props":{"rules":['required',"max_len:20"]}
            },
            "company_type": {
                "type": "r-text-input",
                "props":{"rules":["max_len:50"]}
            },
            "email": {"type": "r-text-input", "props":{"rules":["max_len:50"]}},
            "country": {
                "type": "r-text-input",
                "props":{"rules":["max_len:50"]}
            },
            "default_currency": {
                "type": "r-text-input",
                "props":{"rules":["max_len:50"]}
            },
            "is_active": {
                "type": "r-switch",
                
            },
            "updated_at": {
                "type": "r-time-ago",
                "formInput": False,
                "label": "آخرین تحدیث",
            },
            "created_at": {
                "type": "r-date-input",
                "formInput": False,
                "sortable": False,
                "label": "تاریخ ایجاد",
            },
        }
        m.search_fields = ["company_name", "abbr", "email", "country"]
        return JsonResponse(m.index())

    def store(self):
        """
        ایجاد Company جدید
        :method: POST
        :return: JsonResponse
        """
        data = self.__inputs()
        # ذخیره
        Companies(self.request).create(data)
        return JsonResponse(
            {"msg": "stored"}
        )

    def update(self, id):
        """
        بروزرسانی Company
        :method: PUT
        :param id: Company _id
        :return: JsonResponse
        """
        data = self.__inputs(id)
        Companies(self.request).where({"_id": id}).update(data)
        return JsonResponse({"msg": "updated"})

    def delete(self, id):
        """
        حذف Company
        :method: DELETE
        :param id: Company _id
        :return: JsonResponse
        """
        Companies(self.request).where({"_id": id}).delete()


    def get_active_companies(self):
        """
        دریافت لیست شرکت‌های فعال
        :method: GET
        :return: JsonResponse
        """
        companies = Companies(self.request).where({"is_active": True}).get()
        return JsonResponse(companies)

    def show(self, id):
        """
        دریافت جزئیات یک Company
        :method: GET
        :param id: Company _id
        :return: JsonResponse
        """
        company = Companies(self.request).where({"_id": id}).first()
        if not company:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        return JsonResponse(company)

    def show_by_abbr(self, addr):
        """
        دریافت جزئیات یک Company
        :method: GET
        :param abbr: Company abbr
        :return: JsonResponse
        """
        company = Companies(self.request).where({"abbr": abbr}).first()
        if not company:
            return JsonResponse({"msg": "not_found", "success": False}, 404)
        return JsonResponse(company)

