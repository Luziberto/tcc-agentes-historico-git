import socket
import unittest
from contextlib import contextmanager

import dns.message
import dns.nameserver
import dns.rcode
from dns.query import BadResponse


@contextmanager
def mock_udp_recv(wire1, from1, wire2, from2):
    saved = dns.query._udp_recv
    first_time = True

    def mock(sock, max_size, expiration):
        nonlocal first_time
        if first_time:
            first_time = False
            return wire1, from1
        else:
            return wire2, from2

    try:
        dns.query._udp_recv = mock
        yield None
    finally:
        dns.query._udp_recv = saved


class TestMismatchedUDPResponseHandling(unittest.TestCase):
    def test_mismatched_response_does_not_abort_lookup(self):
        q = dns.message.make_query("example.", "A")

        # First arriving packet has mismatched transaction ID (attacker spoof or cross-talk)
        bad_r = dns.message.make_response(q)
        bad_r.id = (q.id + 1) % 65536
        bad_r_wire = bad_r.to_wire()

        # Second arriving packet is the legitimate response matching query ID
        good_r = dns.message.make_response(q)
        good_r.set_rcode(dns.rcode.NOERROR)
        good_r_wire = good_r.to_wire()

        ns = dns.nameserver.Do53Nameserver("127.0.0.1")
        with mock_udp_recv(bad_r_wire, ("127.0.0.1", 53), good_r_wire, ("127.0.0.1", 53)):
            # In vulnerable code (V), Do53Nameserver fails immediately with BadResponse on the first packet.
            # In fixed code (F), mismatched packets are ignored and the valid response is returned.
            response = ns.query(q, timeout=2.0, source=None, source_port=0, max_size=False)
            self.assertEqual(response.rcode(), dns.rcode.NOERROR)
            self.assertEqual(response.id, q.id)


if __name__ == "__main__":
    unittest.main()
