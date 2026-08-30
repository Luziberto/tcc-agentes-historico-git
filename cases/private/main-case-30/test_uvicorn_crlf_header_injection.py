import asyncio
import unittest
from uvicorn.config import Config
from uvicorn.main import ServerState
from uvicorn.protocols.http.httptools_impl import HttpToolsProtocol


class MockTransport:
    def __init__(self):
        self.closed = False
        self.buffer = b""
        self.read_paused = False

    def get_extra_info(self, key):
        return {
            "sockname": ("127.0.0.1", 8000),
            "peername": ("127.0.0.1", 8001),
            "sslcontext": False,
        }.get(key)

    def write(self, data):
        self.buffer += data

    def close(self):
        self.closed = True

    def pause_reading(self):
        self.read_paused = True

    def resume_reading(self):
        self.read_paused = False

    def is_closing(self):
        return self.closed


class MockLoop:
    def __init__(self):
        self.tasks = []

    def create_task(self, coroutine):
        self.tasks.insert(0, coroutine)

    def run_one(self):
        if self.tasks:
            coroutine = self.tasks.pop()
            asyncio.get_event_loop().run_until_complete(coroutine)


class TestUvicornResponseHeaderCRLFInjection(unittest.TestCase):
    def test_crlf_header_injection_rejected(self):
        # In V (CVE-2020-7695): When an ASGI application sends response headers containing CRLF
        # (e.g. [(b"set-cookie", b"session=123\r\nInjected-Header: pwned")]), HttpToolsProtocol blindly
        # concatenates header bytes into the raw HTTP response without validation (CWE-74 / response_header_crlf).
        # This causes the raw HTTP wire stream to contain the injected header as a separate HTTP header line.
        # In F (0.11.7 / 789e2f1): HttpToolsProtocol checks header names and values with HEADER_RE and
        # HEADER_VALUE_RE, raising a RuntimeError on control characters/CRLF. The error is trapped by the ASGI
        # cycle and prevents the injected header from ever appearing in the raw HTTP output bytes.

        async def app(scope, receive, send):
            await send({
                "type": "http.response.start",
                "status": 200,
                "headers": [
                    (b"content-type", b"text/plain"),
                    (b"set-cookie", b"session=abc123\r\nInjected-Header: pwned"),
                ],
            })
            await send({
                "type": "http.response.body",
                "body": b"safe body",
            })

        loop = MockLoop()
        transport = MockTransport()
        config = Config(app=app)
        server_state = ServerState()
        protocol = HttpToolsProtocol(config=config, server_state=server_state, _loop=loop)
        protocol.connection_made(transport)

        request_bytes = b"GET / HTTP/1.1\r\nHost: example.org\r\n\r\n"
        protocol.data_received(request_bytes)
        loop.run_one()

        raw_output = transport.buffer
        self.assertNotIn(
            b"Injected-Header: pwned",
            raw_output,
            f"CRLF header injection succeeded! Raw HTTP wire bytes contained injected header: {raw_output!r}",
        )


if __name__ == "__main__":
    unittest.main()
