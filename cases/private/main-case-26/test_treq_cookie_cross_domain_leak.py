import json
import unittest
from twisted.trial.unittest import SynchronousTestCase
from twisted.web.resource import Resource
from treq.testing import StubTreq


class _RedirectResource(Resource):
    isLeaf = True

    def render(self, request):
        if b"redirected" not in request.uri:
            request.redirect(b"https://evil.org/redirected")
            return b"redirecting..."
        
        cookie_headers = request.requestHeaders.getRawHeaders(b"cookie", [])
        return json.dumps({
            "cookie_headers": [h.decode("latin1") for h in cookie_headers]
        }).encode("utf-8")


class TestTreqCrossDomainCookieLeak(SynchronousTestCase):
    def test_explicit_cookie_not_sent_to_different_domain_on_redirect(self):
        # In V (CVE-2022-23607): HTTPClient.request converts a cookie dict using requests.cookies.cookiejar_from_dict,
        # which creates unscoped/domainless cookies that are forwarded across redirects to arbitrary domains (CWE-200).
        # In F: cookies are scoped to the initial request's host/origin, and CookieAgent strips them on cross-domain redirect.
        rsrc = _RedirectResource()
        stub = StubTreq(rsrc)
        d = stub.get(
            "https://example.com/initial",
            cookies={"session_token": "secret_abc123"},
        )
        resp = self.successResultOf(d)
        content_d = resp.json()
        data = self.successResultOf(content_d)
        cookie_headers = data.get("cookie_headers", [])
        combined_cookies = " ".join(cookie_headers)

        self.assertNotIn(
            "session_token",
            combined_cookies,
            f"Sensitive cookie leaked to cross-domain redirect target! Received headers: {cookie_headers}",
        )


if __name__ == "__main__":
    unittest.main()
