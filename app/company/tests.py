"""
Company Module Tests - تست‌های ماژول Company
"""

import unittest
from datetime import datetime
from unittest.mock import MagicMock, Mock

from bson import ObjectId

from app.company.model import Companies, Company


class TestCompanyModel(unittest.TestCase):
    """تست‌های Model Company"""

    def setUp(self):
        """تنظیم اولیه برای تست"""
        self.mock_request = Mock()
        self.companies = Companies(self.mock_request)




if __name__ == "__main__":
    unittest.main()
