import unittest

from html_sanitizer import Sanitizer


class TestUnicodeNormalizationSanitization(unittest.TestCase):
    def test_fullwidth_unicode_disallowed_tag_sanitized(self):
        # In vulnerable code (V): Unicode normalization happens AFTER HTML parsing and cleaning,
        # so fullwidth characters like \uff1c (<) bypass tag sanitization and decode into raw HTML tags (<img src=x onerror=...>).
        # In fixed code (F): Unicode normalization is performed BEFORE parsing, correctly eliminating disallowed tags.
        sanitizer = Sanitizer()
        payload = "\uff1cimg src=x onerror=\uff02alert(window.location)\uff02\uff1e"
        cleaned = sanitizer.sanitize(payload)
        self.assertEqual(cleaned, "")


if __name__ == "__main__":
    unittest.main()
