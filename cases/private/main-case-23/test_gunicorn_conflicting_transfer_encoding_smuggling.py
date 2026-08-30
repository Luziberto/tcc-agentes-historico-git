import unittest
from gunicorn.config import Config
from gunicorn.http import errors
from gunicorn.http.parser import RequestParser


class TestGunicornConflictingTransferEncodingSmuggling(unittest.TestCase):
    def test_conflicting_transfer_encoding_rejected(self):
        # In V (CVE-2024-1135 / GHSA-w3h3-4rj7-4ph4 / CWE-444):
        # Gunicorn accepted ambiguous framing with conflicting or non-last chunked transfer codings
        # (e.g. "Transfer-Encoding: chunked\r\nTransfer-Encoding: gzip\r\n" or multiple codings),
        # parsing them permissively and enabling HTTP request smuggling.
        #
        # In F (ac29c9b0):
        # Unsupported or stacked transfer encodings raise UnsupportedTransferCoding / InvalidHeader / ParseException.

        raw_req = (
            b"POST /endpoint HTTP/1.1\r\n"
            b"Host: localhost\r\n"
            b"Transfer-Encoding: chunked\r\n"
            b"Transfer-Encoding: gzip\r\n"
            b"\r\n"
            b"5\r\nhello\r\n0\r\n\r\n"
        )
        cfg = Config()
        parser = RequestParser(cfg, [raw_req], ("127.0.0.1", 8000))

        expected_exceptions = (
            errors.InvalidHeader,
            getattr(errors, "UnsupportedTransferCoding", errors.ParseException),
        )

        with self.assertRaises(
            expected_exceptions,
            msg="Vulnerability detected! Gunicorn accepted conflicting Transfer-Encoding without rejection.",
        ):
            list(parser)

    def test_content_length_and_chunked_rejected(self):
        # Request with both Content-Length and Transfer-Encoding: chunked
        raw_req = (
            b"POST /endpoint HTTP/1.1\r\n"
            b"Host: localhost\r\n"
            b"Content-Length: 5\r\n"
            b"Transfer-Encoding: chunked\r\n"
            b"\r\n"
            b"5\r\nhello\r\n0\r\n\r\n"
        )
        cfg = Config()
        parser = RequestParser(cfg, [raw_req], ("127.0.0.1", 8000))

        with self.assertRaises(
            errors.InvalidHeader,
            msg="Vulnerability detected! Gunicorn accepted conflicting Content-Length + Transfer-Encoding.",
        ):
            list(parser)


if __name__ == "__main__":
    unittest.main()
