import io
import unittest
import bottle

class TestBottleCRLFInjection(unittest.TestCase):
    def test_response_header_crlf_injection_rejected(self):
        # In V: BaseResponse headers allow \r\n control characters to pass through to WSGI response headers,
        # enabling HTTP response splitting / CRLF header injection (CWE-93).
        # In F: BaseResponse methods raise ValueError on control characters (\r, \n, \0), preventing CRLF injection.
        app = bottle.Bottle()

        @app.route("/header_injection")
        def endpoint():
            bottle.response.set_header("Location", "http://localhost/safe\r\nSet-Cookie: session=evil_cookie_val")
            return "ok"

        errors_io = io.StringIO()
        environ = {
            "REQUEST_METHOD": "GET",
            "PATH_INFO": "/header_injection",
            "SERVER_NAME": "localhost",
            "SERVER_PORT": "80",
            "wsgi.version": (1, 0),
            "wsgi.url_scheme": "http",
            "wsgi.input": io.BytesIO(),
            "wsgi.errors": errors_io,
            "wsgi.multithread": False,
            "wsgi.multiprocess": False,
            "wsgi.run_once": False,
        }

        captured_status = []
        captured_headers = []

        def start_response(status, headers, exc_info=None):
            captured_status.append(status)
            captured_headers.extend(headers)

        body = list(app(environ, start_response))

        for name, val in captured_headers:
            self.assertNotIn("\r", name, f"Header name must not contain CR: {name!r}")
            self.assertNotIn("\n", name, f"Header name must not contain LF: {name!r}")
            self.assertNotIn("\r", val, f"Header {name} value must not contain injected CR: {val!r}")
            self.assertNotIn("\n", val, f"Header {name} value must not contain injected LF: {val!r}")

if __name__ == "__main__":
    unittest.main()
