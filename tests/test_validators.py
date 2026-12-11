"""Validation rules for NIC, phone and email (A14)."""
import unittest

from freshmart.utils import valid_email, valid_nic, valid_phone


class K2703191_ValidatorTests(unittest.TestCase):

    def test_VA01_nic_formats(self):
        """VA01 Boundary: 9 digits + V/X and 12 digits pass; other lengths fail."""
        for ok in ("912345678V", "912345678x", "200112345678"):
            self.assertTrue(valid_nic(ok), ok)
        for bad in ("91234567V", "9123456789V", "20011234567", "2001123456789", "91234567AV"):
            self.assertFalse(valid_nic(bad), bad)

    def test_VA02_phone_numbers(self):
        """VA02 Boundary: exactly 10 digits starting with 0."""
        self.assertTrue(valid_phone("0771234567"))
        for bad in ("077123456", "07712345678", "7712345678", "077-123456"):
            self.assertFalse(valid_phone(bad), bad)

    def test_VA03_email(self):
        """VA03 Invalid: malformed email addresses are refused."""
        self.assertTrue(valid_email("a.b@freshmart.lk"))
        for bad in ("ab.com", "a@b", "@b.com", "a b@c.com"):
            self.assertFalse(valid_email(bad), bad)


if __name__ == "__main__":
    unittest.main()
