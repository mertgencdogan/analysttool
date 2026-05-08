import unittest
from src.utils.format_helper import FormatHelper

class TestFormatHelper(unittest.TestCase):
    def test_format_size(self):
        self.assertEqual(FormatHelper.format_size(1024), "1.00 KB")
        self.assertEqual(FormatHelper.format_size(1048576), "1.00 MB")

if __name__ == '__main__':
    unittest.main()