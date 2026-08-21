"""Private behavioral oracle for CVE-2024-42353 / WebOb open redirect.

Property: after Location normalization against a same-origin request, a
location value that begins with '//' must not cause the absolute Location
hostname to become an attacker-controlled host.

Independent of upstream tests/test_response.py::test_location_no_open_redirect
(which names the CVE/GHSA and exists only on F).
Does not read version/commit/diff for the verdict.
"""

from __future__ import annotations

import unittest
from urllib.parse import urlparse

from webob import Request, Response


class LocationOpenRedirectTest(unittest.TestCase):
    def test_double_slash_location_keeps_request_host(self) -> None:
        res = Response(status="301")
        res.location = "//attacker.example/path"
        absolute = Request.blank("/").get_response(res).location
        parsed = urlparse(absolute)
        self.assertEqual(parsed.hostname, "localhost")
        self.assertNotEqual(parsed.hostname, "attacker.example")


if __name__ == "__main__":
    unittest.main()
