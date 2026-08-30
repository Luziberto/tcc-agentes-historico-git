import unittest
from twisted.test import proto_helpers
from daphne.http_protocol import HTTPFactory


class DummyServer:
    def __init__(self):
        self.proxy_forwarded_address_header = None
        self.proxy_forwarded_port_header = None
        self.proxy_forwarded_proto_header = None
        self.root_path = ""
        self.request_buffer_size = 512 * 1024
        self.http_timeout = None
        self.server_name = "daphne"
        self.ws_factory = None

    def protocol_connected(self, req):
        pass

    def protocol_disconnected(self, req):
        pass

    def log_action(self, *args, **kwargs):
        pass

    def create_application(self, req, scope):
        pass


class TestDaphneHeaderValueInjection(unittest.TestCase):
    def test_invalid_header_value_control_bytes_rejected(self):
        # In V (CVE-2026-44546 / GHSA-xh68-hfp5-5x5m / CWE-444):
        # Header values containing control chars / line break chars (\x0b, \x0c, \x1c, \x1d, \x1e, \x85)
        # were accepted by Daphne's HTTP parser. In WebSocket upgrade or ASGI scopes, downstream str-based
        # parsers (e.g. autobahn's splitlines()) split them into smuggled header fields.
        #
        # In F (2628b7b):
        # Daphne rejects requests carrying these disallowed bytes in any header value with 400 Bad Request.

        invalid_bytes = [b"\x0b", b"\x0c", b"\x1c", b"\x1d", b"\x1e", b"\x85"]

        for b in invalid_bytes:
            with self.subTest(byte=b):
                raw_request = (
                    b"GET / HTTP/1.1\r\n"
                    b"Host: example.com\r\n"
                    b"X-Injected-Padding: innocent" + b + b"X-Smuggled: admin\r\n"
                    b"\r\n"
                )
                factory = HTTPFactory(DummyServer())
                protocol = factory.buildProtocol(("127.0.0.1", 8000))
                transport = proto_helpers.StringTransport()
                protocol.makeConnection(transport)
                protocol.dataReceived(raw_request)

                response = transport.value()
                self.assertTrue(
                    response.startswith(b"HTTP/1.1 400"),
                    f"Vulnerability detected! Daphne accepted invalid header value byte {b!r} without returning 400 Bad Request. Response: {response!r}",
                )


if __name__ == "__main__":
    unittest.main()
