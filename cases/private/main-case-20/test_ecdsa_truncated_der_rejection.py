import unittest
from ecdsa.der import remove_octet_string, remove_constructed, remove_implicit, UnexpectedDER

class TestPythonECDSATruncatedDER(unittest.TestCase):
    def test_remove_octet_string_rejects_truncated_length(self):
        # In V: lengths exceeding buffer size are not validated against buffer length,
        # causing unhandled internal IndexError or slice anomalies instead of clean semantic rejection.
        # In F: remove_octet_string raises UnexpectedDER when declared length exceeds buffer length (CWE-130).
        bad = b"\x04\x82\x10\x00" + b"ABC"
        with self.assertRaises(UnexpectedDER):
            remove_octet_string(bad)

    def test_remove_constructed_rejects_truncated_length(self):
        bad = b"\xA0\x82\x10\x00" + b"ABC"
        with self.assertRaises(UnexpectedDER):
            remove_constructed(bad)

    def test_remove_implicit_rejects_truncated_length(self):
        bad = b"\x80\x82\x10\x00" + b"ABC"
        with self.assertRaises(UnexpectedDER):
            remove_implicit(bad)

if __name__ == "__main__":
    unittest.main()
