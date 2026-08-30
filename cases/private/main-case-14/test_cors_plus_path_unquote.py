import unittest

from flask import Flask
from flask_cors import CORS


class TestCorsPathPlusUnquote(unittest.TestCase):
    def test_cors_matches_literal_plus_in_path(self):
        # In vulnerable code (V): URL path is unquoted using unquote_plus, turning '+' into a space ' '.
        # Consequently, a route with literal '+' in path (/service+path) fails to match its CORS resource regex (r'/service\+path'),
        # causing CORS headers to not be set (or mistakenly matching /service path).
        # In fixed code (F): URL path is unquoted using standard unquote, preserving '+' and correctly matching the regex.
        app = Flask(__name__)
        CORS(
            app,
            resources={
                r"/service\+path": {"origins": ["http://allowed-origin.com"]},
            },
        )

        @app.route("/service+path")
        def plus_endpoint():
            return "ok"

        client = app.test_client()
        resp = client.get("/service+path", headers={"Origin": "http://allowed-origin.com"})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(
            resp.headers.get("Access-Control-Allow-Origin"),
            "http://allowed-origin.com",
            "Access-Control-Allow-Origin must be set for literal plus path matching its CORS resource",
        )


if __name__ == "__main__":
    unittest.main()
