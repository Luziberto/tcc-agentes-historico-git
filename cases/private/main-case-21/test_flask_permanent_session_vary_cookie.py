import unittest
import flask


class TestFlaskPermanentSessionVaryCookie(unittest.TestCase):
    def test_unmodified_permanent_session_refresh_sets_vary_cookie(self):
        # In V (CVE-2023-30861): When a permanent session is refreshed on a request where the session
        # was not accessed or modified in the view (session.accessed == False), Flask refreshes the cookie
        # but fails to include "Vary: Cookie", risking sensitive cached responses in downstream caches (CWE-539).
        # In F: Flask consistently includes "Vary: Cookie" whenever a session cookie is set, refreshed, or deleted.
        app = flask.Flask(__name__)
        app.secret_key = "insecure-test-secret"
        app.config["SESSION_REFRESH_EACH_REQUEST"] = True

        @app.get("/login")
        def login():
            flask.session["user_id"] = "user_123"
            flask.session.permanent = True
            return "login ok"

        @app.get("/cached_profile")
        def cached_profile():
            # Session is not accessed or modified in this view
            return "profile data"

        client = app.test_client()
        login_res = client.get("/login")
        self.assertEqual(login_res.status_code, 200)

        profile_res = client.get("/cached_profile")
        self.assertEqual(profile_res.status_code, 200)

        vary_header = profile_res.headers.get("Vary", "")
        vary_values = [v.strip().lower() for v in vary_header.split(",") if v.strip()]
        self.assertIn(
            "cookie",
            vary_values,
            f"Vary header must contain 'Cookie' to prevent downstream caching of private responses. Got: {vary_header!r}",
        )


if __name__ == "__main__":
    unittest.main()
