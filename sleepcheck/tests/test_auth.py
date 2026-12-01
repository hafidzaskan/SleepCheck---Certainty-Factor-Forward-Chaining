"""Unit test modul autentikasi pakar."""

import unittest

from app.domain.auth import active_username, build_auth_record, verify_pakar_login


class AuthTest(unittest.TestCase):
    def test_default_credentials_accepted(self):
        self.assertTrue(verify_pakar_login("pakar", "pakar123"))
        self.assertTrue(verify_pakar_login("PAKAR", "pakar123"))

    def test_wrong_credentials_rejected(self):
        self.assertFalse(verify_pakar_login("pakar", "salah"))
        self.assertFalse(verify_pakar_login("orangasing", "pakar123"))
        self.assertFalse(verify_pakar_login("", "pakar123"))
        self.assertFalse(verify_pakar_login("pakar", ""))

    def test_custom_auth_record_overrides_default(self):
        record = build_auth_record("dr_tidur", "rahasia99")
        self.assertEqual(active_username(record), "dr_tidur")
        self.assertTrue(verify_pakar_login("dr_tidur", "rahasia99", stored_auth=record))
        self.assertFalse(verify_pakar_login("pakar", "pakar123", stored_auth=record))
        self.assertFalse(verify_pakar_login("dr_tidur", "pakar123", stored_auth=record))

    def test_rejects_short_username_or_password(self):
        with self.assertRaises(ValueError):
            build_auth_record("ab", "12345")
        with self.assertRaises(ValueError):
            build_auth_record("pakar", "123")


if __name__ == "__main__":
    unittest.main()
