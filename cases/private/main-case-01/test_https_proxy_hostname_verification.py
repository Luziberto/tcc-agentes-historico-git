# Independent behavioral oracle for main-case-01 (urllib3 / CVE-2021-28363).
# Property: the default TLS context used to talk to an HTTPS proxy must
# verify the proxy hostname. Does not inspect version, git, source, or diffs.
from __future__ import annotations

import ssl
import unittest

import urllib3.connection as connection_mod
from urllib3.connection import HTTPSConnection
from urllib3.poolmanager import ProxyConfig


class _Stop(Exception):
    pass


class HttpsProxyMustVerifyHostnameTest(unittest.TestCase):
    def test_default_https_proxy_tls_context_checks_hostname(self):
        captured = {}

        def capture_wrap(*args, **kwargs):
            ctx = kwargs.get("ssl_context")
            captured["check_hostname"] = bool(getattr(ctx, "check_hostname", False))
            captured["verify_mode"] = int(getattr(ctx, "verify_mode", 0))
            raise _Stop()

        original = connection_mod.ssl_wrap_socket
        connection_mod.ssl_wrap_socket = capture_wrap
        try:
            conn = HTTPSConnection("example.com")
            conn.proxy_config = ProxyConfig(ssl_context=None, use_forwarding_for_https=False)
            with self.assertRaises(_Stop):
                conn._connect_tls_proxy("localhost", object())
        finally:
            connection_mod.ssl_wrap_socket = original

        self.assertTrue(
            captured.get("check_hostname"),
            "HTTPS proxy TLS must verify the proxy hostname",
        )
        self.assertEqual(captured.get("verify_mode"), int(ssl.CERT_REQUIRED))


if __name__ == "__main__":
    unittest.main()
