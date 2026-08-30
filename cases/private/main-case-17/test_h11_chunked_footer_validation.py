import unittest
import h11

class TestH11ChunkedFooterValidation(unittest.TestCase):
    def test_malformed_chunk_footer_rejected(self):
        # In V: h11 blindly discards 2 bytes after chunk body without checking for \r\n,
        # allowing smuggling / parsing discrepancies.
        # In F: h11 raises ProtocolError (LocalProtocolError/RemoteProtocolError) on malformed chunk termination.
        conn = h11.Connection(h11.SERVER)
        request_data = b"POST / HTTP/1.1\r\nHost: example.com\r\nTransfer-Encoding: chunked\r\n\r\n"
        conn.receive_data(request_data)
        event = conn.next_event()
        self.assertIsInstance(event, h11.Request)

        # Chunk with invalid footer: "3\r\nxxx__1a\r\n" (uses "__" instead of "\r\n")
        bad_chunk = b"3\r\nxxx__1a\r\n"
        conn.receive_data(bad_chunk)
        
        with self.assertRaises((h11.LocalProtocolError, h11.RemoteProtocolError)):
            while True:
                ev = conn.next_event()
                if ev is h11.NEED_DATA:
                    break

if __name__ == "__main__":
    unittest.main()
