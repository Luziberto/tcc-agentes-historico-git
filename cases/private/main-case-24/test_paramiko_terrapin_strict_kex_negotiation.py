import socket
import unittest
import paramiko
from paramiko.common import cMSG_KEXINIT
from paramiko.transport import Transport


class TestParamikoTerrapinStrictKexNegotiation(unittest.TestCase):
    def test_client_advertises_strict_kex_in_kexinit(self):
        s1, s2 = socket.socketpair()
        try:
            client = Transport(s1)
            client._send_kex_init()
            packet_data = s2.recv(4096)
            self.assertIn(
                b"kex-strict-c-v00@openssh.com",
                packet_data,
                "Vulnerability detected! Paramiko client did not advertise strict key exchange (kex-strict-c-v00@openssh.com) to prevent Terrapin attack (CVE-2023-48795).",
            )
        finally:
            s1.close()
            s2.close()

    def test_server_advertises_strict_kex_in_kexinit(self):
        s1, s2 = socket.socketpair()
        try:
            server = Transport(s1)
            server.server_mode = True
            server._send_kex_init()
            packet_data = s2.recv(4096)
            self.assertIn(
                b"kex-strict-s-v00@openssh.com",
                packet_data,
                "Vulnerability detected! Paramiko server did not advertise strict key exchange (kex-strict-s-v00@openssh.com) to prevent Terrapin attack (CVE-2023-48795).",
            )
        finally:
            s1.close()
            s2.close()

    def test_strict_kex_agreement_and_message_order_exception(self):
        self.assertTrue(
            hasattr(paramiko, "MessageOrderError"),
            "Vulnerability detected! Paramiko does not implement MessageOrderError to terminate out-of-order handshake injection.",
        )


if __name__ == "__main__":
    unittest.main()
