"""
Company Utilities - توابع کمکی مرتبط با Company
"""

from datetime import datetime
from typing import Dict, List, Optional

from bson import ObjectId


class CompanyUtilities:
    """کلاس شامل توابع کمکی برای Company"""

    @staticmethod
    def format_company_display(company: dict) -> str:
        """فرمت‌کردن نمایش شرکت

        Args:
            company: داده‌های شرکت

        Returns:
            str: نمایش فرمت‌شده شرکت
        """
        name = company.get("company_name", "Unknown")
        abbr = company.get("abbr", "")
        return f"{name} ({abbr})" if abbr else name

    @staticmethod
    def validate_currency_code(currency: str) -> bool:
        """بررسی کد واحد پول

        Args:
            currency: کد واحد پول (ISO 4217)

        Returns:
            bool: آیا معتبر است
        """
        valid_currencies = {
            "USD",
            "EUR",
            "GBP",
            "JPY",
            "CHF",
            "CAD",
            "AUD",
            "NZD",
            "CNY",
            "INR",
            "IRR",
            "SAR",
            "AED",
            "QAR",
            "KWD",
            "BHD",
            "OMR",
            "JOD",
            "IQD",
            "LBP",
            "EGP",
            "TND",
            "DZD",
            "MAD",
            "MZN",
            "ZAR",
            "GHS",
            "NGN",
            "KES",
            "UGX",
            "ETB",
            "MUR",
            "SCR",
            "COM",
            "VEF",
            "BRL",
            "MXN",
            "ARS",
            "CLP",
            "COP",
            "PEN",
            "RUB",
            "TRY",
            "SEK",
            "NOK",
            "DKK",
            "CZK",
            "PLN",
            "HUF",
            "RON",
            "BGN",
            "HRK",
            "SIT",
            "SKK",
            "HKD",
            "SGD",
            "MYR",
            "PHP",
            "THB",
            "IDR",
            "PKR",
            "BDT",
            "LKR",
            "KRW",
            "TWD",
            "VND",
        }
        return currency.upper() in valid_currencies

    @staticmethod
    def get_company_type_label(company_type: str) -> str:
        """دریافت برچسب نوع شرکت

        Args:
            company_type: نوع شرکت

        Returns:
            str: برچسب نوع شرکت
        """
        labels = {
            "sole_proprietor": "متخصص تک",
            "partnership": "شراکت",
            "ltd": "شرکت محدود (Ltd)",
            "plc": "شرکت سهامی عام (PLC)",
            "pvt_ltd": "شرکت سهامی خاص (PVT LTD)",
            "ngo": "سازمان غیر دولتی (NGO)",
            "govt": "نهاد دولتی",
            "trust": "موسسه خیریه",
            "coop": "تعاونی",
            "other": "سایر",
        }
        return labels.get(company_type, company_type)

    @staticmethod
    def calculate_company_age(created_at: datetime) -> dict:
        """محاسبه سن شرکت

        Args:
            created_at: تاریخ ایجاد شرکت

        Returns:
            dict: اطلاعات سن شرکت
        """
        now = datetime.now()
        diff = now - created_at

        years = diff.days // 365
        months = (diff.days % 365) // 30
        days = diff.days % 30

        return {
            "years": years,
            "months": months,
            "days": days,
            "total_days": diff.days,
            "formatted": f"{years} سال، {months} ماه و {days} روز",
        }

    @staticmethod
    def validate_country_code(country: str) -> bool:
        """بررسی کد کشور (ISO 3166-1 alpha-2)

        Args:
            country: نام یا کد کشور

        Returns:
            bool: آیا معتبر است
        """
        countries = {
            "US",
            "GB",
            "FR",
            "DE",
            "IT",
            "ES",
            "NL",
            "BE",
            "CH",
            "AT",
            "SE",
            "NO",
            "DK",
            "FI",
            "PL",
            "CZ",
            "SK",
            "HU",
            "RO",
            "BG",
            "GR",
            "PT",
            "IE",
            "LU",
            "MT",
            "CY",
            "HR",
            "SI",
            "LT",
            "LV",
            "EE",
            "RU",
            "UA",
            "BY",
            "MD",
            "TR",
            "IR",
            "IQ",
            "SA",
            "AE",
            "QA",
            "KW",
            "BH",
            "OM",
            "JO",
            "IL",
            "PS",
            "LB",
            "SY",
            "EG",
            "SD",
            "DZ",
            "TN",
            "MA",
            "LY",
            "MR",
            "SN",
            "ML",
            "NE",
            "NG",
            "BJ",
            "BF",
            "CI",
            "GH",
            "LR",
            "SL",
            "GM",
            "GW",
            "GA",
            "CG",
            "CD",
            "KE",
            "UG",
            "ET",
            "TZ",
            "MZ",
            "ZM",
            "ZW",
            "ZA",
            "MG",
            "MW",
            "RW",
            "BW",
            "NA",
            "SO",
            "DJ",
            "ER",
            "SC",
            "MU",
            "YT",
            "RE",
            "MZ",
            "KM",
            "AF",
            "PK",
            "BD",
            "IN",
            "NP",
            "BT",
            "LK",
            "MM",
            "TH",
            "LA",
            "VN",
            "KH",
            "MY",
            "SG",
            "BN",
            "ID",
            "PH",
            "TL",
            "JP",
            "KR",
            "KP",
            "CN",
            "MN",
            "TW",
            "HK",
            "MO",
            "AU",
            "NZ",
            "FJ",
            "SB",
            "VU",
            "WS",
            "KI",
            "TO",
            "TV",
            "PW",
            "FM",
            "MH",
            "MP",
            "GU",
            "CA",
            "US",
            "MX",
            "BZ",
            "CR",
            "NI",
            "HN",
            "SV",
            "GT",
            "PA",
            "CU",
            "DO",
            "HT",
            "JM",
            "BB",
            "TT",
            "BS",
            "AG",
            "LC",
            "VC",
            "GD",
            "DM",
            "KN",
            "BQ",
            "AW",
            "CW",
            "SX",
            "PR",
            "VI",
            "AX",
            "IO",
            "CC",
            "CX",
            "HM",
            "NF",
            "GF",
            "PF",
            "SR",
            "GY",
            "BR",
            "VE",
            "CO",
            "EC",
            "PE",
            "BO",
            "PY",
            "UY",
            "AR",
            "CL",
            "KZ",
            "UZ",
            "TK",
            "KG",
            "TJ",
            "GB",
            "IM",
            "GG",
            "JE",
            "FK",
            "GS",
            "AI",
            "KY",
            "VG",
            "GL",
            "FO",
            "IS",
            "SJ",
            "PM",
            "BL",
            "MF",
            "GP",
            "MQ",
            "MF",
            "SH",
            "SC",
        }
        return country.upper() in countries

    @staticmethod
    def get_region_from_country(country: str) -> str:
        """دریافت منطقه بر اساس کشور

        Args:
            country: کد یا نام کشور

        Returns:
            str: منطقه
        """
        regions = {
            "US": "آمریکای شمالی",
            "CA": "آمریکای شمالی",
            "MX": "آمریکای شمالی",
            "GB": "اروپا",
            "FR": "اروپا",
            "DE": "اروپا",
            "IT": "اروپا",
            "ES": "اروپا",
            "IR": "خاورمیانه",
            "SA": "خاورمیانه",
            "AE": "خاورمیانه",
            "IN": "آسیای جنوبی",
            "CN": "آسیای شرقی",
            "JP": "آسیای شرقی",
            "AU": "استرالیا و اقیانوسیه",
            "BR": "آمریکای جنوبی",
            "EG": "آفریقا",
            "ZA": "آفریقا",
            "NG": "آفریقا",
        }
        return regions.get(country.upper(), "سایر")

    @staticmethod
    def format_currency_display(amount: float, currency: str = "USD") -> str:
        """فرمت‌کردن نمایش پول

        Args:
            amount: مقدار
            currency: واحد پول

        Returns:
            str: نمایش فرمت‌شده
        """
        currency_symbols = {
            "USD": "$",
            "EUR": "€",
            "GBP": "£",
            "JPY": "¥",
            "INR": "₹",
            "IRR": "﷼",
            "SAR": "﷼",
            "AED": "د.إ",
            "CNY": "¥",
        }
        symbol = currency_symbols.get(currency, currency)
        return f"{symbol} {amount:,.2f}"

    @staticmethod
    def get_accounting_year_range(year_start: str, year_end: str) -> dict:
        """دریافت محدوده سال مالی

        Args:
            year_start: تاریخ شروع سال مالی (YYYY-MM-DD)
            year_end: تاریخ پایان سال مالی (YYYY-MM-DD)

        Returns:
            dict: اطلاعات محدوده سال مالی
        """
        try:
            start = datetime.strptime(year_start, "%Y-%m-%d")
            end = datetime.strptime(year_end, "%Y-%m-%d")

            diff = end - start
            return {
                "start": start,
                "end": end,
                "duration_days": diff.days,
                "is_valid": end > start,
            }
        except Exception:
            return {"is_valid": False, "error": "فرمت تاریخ نامعتبر"}

    @staticmethod
    def sanitize_phone_number(phone: str) -> str:
        """تمیزکردن شماره تلفن

        Args:
            phone: شماره تلفن

        Returns:
            str: شماره تلفن تمیزشده
        """
        # حذف فضاهای خالی و علائم خاص
        phone = "".join(c for c in phone if c.isdigit() or c in ["+", "-", " "])
        return phone.strip()

    @staticmethod
    def generate_company_hash(company: dict) -> str:
        """تولید هش برای شرکت (برای بررسی تغییرات)

        Args:
            company: داده‌های شرکت

        Returns:
            str: هش شرکت
        """
        import hashlib
        import json

        # ایجاد رشته‌ای از فیلدهای اصلی
        key_data = {
            "company_name": company.get("company_name"),
            "abbr": company.get("abbr"),
            "email": company.get("email"),
            "country": company.get("country"),
        }

        json_str = json.dumps(key_data, sort_keys=True)
        return hashlib.sha256(json_str.encode()).hexdigest()

    @staticmethod
    def get_company_summary(company: dict) -> dict:
        """دریافت خلاصه‌ای از اطلاعات شرکت

        Args:
            company: داده‌های شرکت

        Returns:
            dict: خلاصه اطلاعات
        """
        return {
            "id": str(company.get("_id")),
            "name": company.get("company_name"),
            "abbr": company.get("abbr"),
            "status": "فعال" if company.get("is_active") else "غیرفعال",
            "currency": company.get("default_currency", "USD"),
            "country": company.get("country", "نامشخص"),
            "email": company.get("email", "-"),
            "created_at": company.get("created_at"),
            "updated_at": company.get("updated_at"),
        }


# Export utilities
def get_company_display(company: dict) -> str:
    """Shorthand برای format_company_display"""
    return CompanyUtilities.format_company_display(company)


def validate_currency(currency: str) -> bool:
    """Shorthand برای validate_currency_code"""
    return CompanyUtilities.validate_currency_code(currency)


def validate_country(country: str) -> bool:
    """Shorthand برای validate_country_code"""
    return CompanyUtilities.validate_country_code(country)
