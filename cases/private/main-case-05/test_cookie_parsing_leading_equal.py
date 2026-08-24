import unittest
from werkzeug.http import parse_cookie


class TestCookieParsingLeadingEqual(unittest.TestCase):
    def test_cookie_parsing_rejects_leading_equal_spoofing(self):
        raw_cookie = "==__Host-test=injected; __Host-test=legitimate"
        cookies = parse_cookie(raw_cookie)
        self.assertEqual(cookies.get("__Host-test"), "legitimate")
        self.assertNotIn("injected", cookies.values())


if __name__ == "__main__":
    unittest.main()
