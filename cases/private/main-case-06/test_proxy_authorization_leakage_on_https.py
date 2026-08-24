import unittest
import requests


class TestProxyAuthorizationHttps(unittest.TestCase):
    def test_proxy_authorization_not_appended_to_https_request(self):
        session = requests.Session()
        proxies = {
            "http": "http://user:secret@proxy.local:8080",
            "https": "http://user:secret@proxy.local:8090",
        }
        req = requests.Request("GET", "https://example.org/secure")
        prep = req.prepare()
        session.rebuild_proxies(prep, proxies)

        self.assertNotIn("Proxy-Authorization", prep.headers)


if __name__ == "__main__":
    unittest.main()
