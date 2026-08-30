import unittest
from waitress.adjustments import Adjustments
from waitress.channel import HTTPChannel


class DummySock:
    blocking = False
    closed = False

    def __init__(self):
        self.sent = b""

    def setblocking(self, *arg):
        self.blocking = True

    def fileno(self):
        return 100

    def getpeername(self):
        return ("127.0.0.1", 10000)

    def getsockname(self):
        return ("127.0.0.1", 8080)

    def getsockopt(self, level, option):
        return 2048

    def close(self):
        self.closed = True

    def send(self, data):
        self.sent += data
        return len(data)

    def recv(self, buffer_size):
        result = self.sent[:buffer_size]
        self.sent = self.sent[buffer_size:]
        return result


class DummyServer:
    def __init__(self, adj):
        self.adj = adj
        self.tasks = []
        self.active_channels = {}
        self.application = lambda environ, start_response: [b"OK"]

    def add_task(self, task):
        self.tasks.append(task)

    def pull_trigger(self):
        pass


class DummyLock:
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class TestLookaheadBadRequest(unittest.TestCase):
    def test_lookahead_bad_request_drops_pipelined_data(self):
        invalid_request = [
            "GET / HTTP/1.1",
            "Host: localhost:8080",
            "Content-length: -1",
            "",
        ]
        invalid_len = len("".join(x + "\r\n" for x in invalid_request))

        second_request = [
            "POST / HTTP/1.1",
            "Host: localhost:8080",
            "Content-Length: 1",
            "",
            "x",
        ]
        full_data = "".join(x + "\r\n" for x in (invalid_request + second_request)).encode("ascii")

        adj = Adjustments(channel_request_lookahead=5, recv_bytes=invalid_len)
        sock = DummySock()
        server = DummyServer(adj)
        channel = HTTPChannel(server, sock, ("127.0.0.1", 10000), adj=adj, map={})
        channel.outbuf_lock = DummyLock()

        # Send full request data into dummy socket
        sock.send(full_data)

        # 1. Read first invalid request
        channel.handle_read()
        self.assertEqual(len(channel.requests), 1)

        # 2. Service task to trigger error response and set close_when_flushed
        server.tasks[0].service()
        self.assertTrue(channel.close_when_flushed)

        # 3. Read remaining pipelined bytes
        channel.handle_read()
        channel.handle_read()

        # In vulnerable code (V), pipelined request is queued (len == 1).
        # In fixed code (F), pipelined data on closing connection is dropped (len == 0).
        self.assertEqual(len(channel.requests), 0)


if __name__ == "__main__":
    unittest.main()
