"""PF-03/PF-04 regression tests (Phase 0 audit, P0 security pack).

Run with: python -m unittest discover -s tests -v
"""

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

_tmp = tempfile.mkdtemp()
os.environ.setdefault("DATABASE_PATH", str(Path(_tmp) / "test.db"))
os.environ.setdefault("SECRET_KEY", "test-secret")

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import app as portfolio  # noqa: E402
import config as portfolio_config  # noqa: E402

STRONG = "x" * 48


class SecretKeyResolutionTestCase(unittest.TestCase):
    def test_production_missing_secret_fails_closed(self):
        with self.assertRaises(RuntimeError):
            portfolio_config.resolve_secret_key({"APP_ENV": "production"})

    def test_production_placeholder_secret_fails_closed(self):
        with self.assertRaises(RuntimeError):
            portfolio_config.resolve_secret_key(
                {"APP_ENV": "production", "SECRET_KEY": "local-development-only-change-me"}
            )

    def test_production_short_secret_fails_closed(self):
        with self.assertRaises(RuntimeError):
            portfolio_config.resolve_secret_key(
                {"APP_ENV": "production", "SECRET_KEY": "short"}
            )

    def test_https_site_url_is_production_and_fails_closed(self):
        with self.assertRaises(RuntimeError):
            portfolio_config.resolve_secret_key(
                {"SITE_URL": "https://uditbhardwaj.pythonanywhere.com"}
            )

    def test_hosted_env_is_production_and_fails_closed(self):
        with self.assertRaises(RuntimeError):
            portfolio_config.resolve_secret_key({"VERCEL": "1"})

    def test_production_strong_secret_accepted(self):
        self.assertEqual(
            portfolio_config.resolve_secret_key(
                {"APP_ENV": "production", "SECRET_KEY": STRONG}
            ),
            STRONG,
        )

    def test_explicit_development_fallback_allowed(self):
        self.assertEqual(
            portfolio_config.resolve_secret_key({"APP_ENV": "development"}),
            "local-development-only-change-me",
        )

    def test_no_env_and_no_secret_fails_closed(self):
        with self.assertRaises(RuntimeError):
            portfolio_config.resolve_secret_key({})

    def test_import_fails_closed_in_production_without_secret(self):
        env = dict(os.environ)
        env.update({"APP_ENV": "production", "SECRET_KEY": "", "SITE_URL": ""})
        result = subprocess.run(
            [sys.executable, "-c", "import config"],
            cwd=str(Path(__file__).resolve().parent.parent),
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("SECRET_KEY", result.stderr)


class CookieSecureResolutionTestCase(unittest.TestCase):
    def test_production_cookie_secure_cannot_be_disabled(self):
        self.assertTrue(
            portfolio_config.resolve_cookie_secure(
                {"APP_ENV": "production", "COOKIE_SECURE": "0"}
            )
        )

    def test_https_cookie_secure_default_on(self):
        self.assertTrue(
            portfolio_config.resolve_cookie_secure(
                {"SITE_URL": "https://uditbhardwaj.pythonanywhere.com"}
            )
        )

    def test_local_http_cookie_secure_default_off(self):
        self.assertFalse(
            portfolio_config.resolve_cookie_secure({"APP_ENV": "development"})
        )

    def test_local_cookie_secure_can_be_forced_on(self):
        self.assertTrue(
            portfolio_config.resolve_cookie_secure({"COOKIE_SECURE": "1"})
        )

    def test_session_cookie_flags_configured(self):
        self.assertTrue(portfolio.app.config["SESSION_COOKIE_HTTPONLY"])
        self.assertEqual(portfolio.app.config["SESSION_COOKIE_SAMESITE"], "Lax")
        self.assertIn("SESSION_COOKIE_SECURE", portfolio.app.config)


class AdminLoginHardeningTestCase(unittest.TestCase):
    def setUp(self):
        portfolio.app.config["TESTING"] = True
        portfolio._submissions.clear()
        portfolio._admin_login_failures.clear()
        self.client = portfolio.app.test_client()
        self._saved_admin = (
            portfolio.app.config.get("ADMIN_USERNAME", ""),
            portfolio.app.config.get("ADMIN_PASSWORD_HASH", ""),
        )

    def tearDown(self):
        portfolio.app.config["ADMIN_USERNAME"] = self._saved_admin[0]
        portfolio.app.config["ADMIN_PASSWORD_HASH"] = self._saved_admin[1]
        portfolio._admin_login_failures.clear()

    def csrf_token(self, path="/admin/login"):
        html = self.client.get(path).get_data(as_text=True)
        match = re.search(r'name="csrf_token" value="([^"]+)"', html)
        self.assertIsNotNone(match, path)
        return match.group(1)

    def enable_admin(self):
        from werkzeug.security import generate_password_hash

        portfolio.app.config["ADMIN_USERNAME"] = "udit-admin"
        portfolio.app.config["ADMIN_PASSWORD_HASH"] = generate_password_hash("test-pass-123")

    def attempt_login(self, password):
        return self.client.post(
            "/admin/login",
            data={
                "username": "udit-admin",
                "password": password,
                "csrf_token": self.csrf_token(),
            },
        )

    def test_admin_disabled_without_env_hash(self):
        portfolio.app.config["ADMIN_USERNAME"] = ""
        portfolio.app.config["ADMIN_PASSWORD_HASH"] = ""
        response = self.client.post(
            "/admin/login",
            data={"username": "udit-admin", "password": "x", "csrf_token": self.csrf_token("/")},
        )
        self.assertEqual(response.status_code, 503)

    def test_admin_login_rate_limited_after_five_failures(self):
        self.enable_admin()
        for _ in range(5):
            self.assertEqual(self.attempt_login("wrong-password").status_code, 401)
        # Even the correct password is refused while limited.
        self.assertEqual(self.attempt_login("test-pass-123").status_code, 429)

    def test_successful_login_clears_failure_bucket(self):
        self.enable_admin()
        for _ in range(4):
            self.assertEqual(self.attempt_login("wrong-password").status_code, 401)
        self.assertEqual(self.attempt_login("test-pass-123").status_code, 302)
        self.assertEqual(dict(portfolio._admin_login_failures), {})

    def test_get_logout_not_allowed(self):
        self.assertEqual(self.client.get("/admin/logout").status_code, 405)

    def test_post_logout_requires_csrf(self):
        self.enable_admin()
        self.assertEqual(self.attempt_login("test-pass-123").status_code, 302)
        self.assertEqual(
            self.client.post("/admin/logout", data={"csrf_token": "wrong"}).status_code,
            400,
        )
        # Still logged in after the rejected logout.
        self.assertEqual(self.client.get("/admin").status_code, 200)

    def test_post_logout_with_csrf_logs_out(self):
        self.enable_admin()
        self.assertEqual(self.attempt_login("test-pass-123").status_code, 302)
        token = self.csrf_token("/admin")
        response = self.client.post("/admin/logout", data={"csrf_token": token})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.get("/admin").status_code, 302)


if __name__ == "__main__":
    unittest.main()
