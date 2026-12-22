"""Tests for the portfolio app. Run with:  python -m unittest discover -s tests -v"""

import os
import re
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

# Use a temporary database so tests never touch real messages.
_tmp = tempfile.mkdtemp()
os.environ["DATABASE_PATH"] = str(Path(_tmp) / "test.db")
os.environ["SECRET_KEY"] = "test-secret"

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import app as portfolio  # noqa: E402


class PortfolioTestCase(unittest.TestCase):
    def setUp(self):
        portfolio.app.config["TESTING"] = True
        portfolio._submissions.clear()
        self.client = portfolio.app.test_client()

    def csrf_token(self):
        html = self.client.get("/").get_data(as_text=True)
        match = re.search(r'name="csrf_token" value="([^"]+)"', html)
        self.assertIsNotNone(match)
        return match.group(1)

    def valid_payload(self, **overrides):
        payload = {
            "name": "Test Visitor",
            "email": "visitor@example.com",
            "subject": "Freelance project",
            "message": "Hello Udit, I would like a website for my shop.",
            "website": "",
            "csrf_token": self.csrf_token(),
        }
        payload.update(overrides)
        return payload

    def message_count(self):
        connection = sqlite3.connect(os.environ["DATABASE_PATH"])
        try:
            return connection.execute(
                "SELECT COUNT(*) FROM contact_messages"
            ).fetchone()[0]
        finally:
            connection.close()

    def test_home_page(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        for text in [
            "Udit Bhardwaj",
            "NEXORA CRM",
            "Dukh Harta, Sukh Karta",
            "Annapurna AI",
            "CodeAlpha Web Scraping",
            "CodeAlpha Data Visualization",
            "ubtanu1234@gmail.com",
            "https://nexoracrm.pythonanywhere.com/",
            "https://dukharta.pythonanywhere.com/",
            "https://github.com/udit2004-tech",
            "Cogent E Services",
            "AxonCore Tech",
            "Sysslan",
            "Python &amp; SQL Enthusiast",
        ]:
            self.assertIn(text, html)
        # No placeholder links.
        self.assertNotIn('href="#"', html)

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "ok")
        self.assertEqual(response.get_json()["db"], "ok")

    def test_contact_valid_json_is_stored(self):
        before = self.message_count()
        response = self.client.post("/contact", json=self.valid_payload())
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.get_json()["ok"])
        self.assertEqual(self.message_count(), before + 1)

    def test_contact_valid_form_no_js(self):
        before = self.message_count()
        response = self.client.post("/contact", data=self.valid_payload())
        self.assertEqual(response.status_code, 200)
        self.assertIn("Thank you", response.get_data(as_text=True))
        self.assertEqual(self.message_count(), before + 1)

    def test_contact_invalid_email_rejected(self):
        before = self.message_count()
        response = self.client.post(
            "/contact", json=self.valid_payload(email="not-an-email")
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.get_json()["ok"])
        self.assertEqual(self.message_count(), before)

    def test_contact_short_message_rejected(self):
        response = self.client.post("/contact", json=self.valid_payload(message="hi"))
        self.assertEqual(response.status_code, 400)

    def test_contact_missing_csrf_rejected(self):
        payload = self.valid_payload()
        payload["csrf_token"] = "wrong"
        response = self.client.post("/contact", json=payload)
        self.assertEqual(response.status_code, 400)

    def test_honeypot_silently_dropped(self):
        before = self.message_count()
        response = self.client.post(
            "/contact",
            json=self.valid_payload(website="https://spam.example"),
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.message_count(), before)

    def test_404_page(self):
        response = self.client.get("/this-page-does-not-exist")
        self.assertEqual(response.status_code, 404)
        self.assertIn("not found", response.get_data(as_text=True).lower())

    def test_sitemap_and_robots(self):
        sitemap = self.client.get("/sitemap.xml")
        self.assertEqual(sitemap.status_code, 200)
        self.assertIn("<urlset", sitemap.get_data(as_text=True))
        robots = self.client.get("/robots.txt")
        self.assertEqual(robots.status_code, 200)
        self.assertIn("Sitemap:", robots.get_data(as_text=True))

    def test_resume_download(self):
        response = self.client.get("/static/resume/Udit-Bhardwaj-Resume.pdf")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.get_data().startswith(b"%PDF"))
        response.close()

    def test_static_assets_exist(self):
        for path in [
            "/static/css/style.css",
            "/static/js/script.js",
            "/static/images/favicon.png",
            "/static/images/og-image.png",
            "/static/images/project-nexora-crm.png",
        ]:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, path)
            response.close()


class PortfolioV2TestCase(unittest.TestCase):
    """V2: pages, blog, inquiry system, admin, security headers."""

    def setUp(self):
        portfolio.app.config["TESTING"] = True
        portfolio._submissions.clear()
        self.client = portfolio.app.test_client()
        self._saved_admin = (
            portfolio.app.config.get("ADMIN_USERNAME", ""),
            portfolio.app.config.get("ADMIN_PASSWORD_HASH", ""),
        )

    def tearDown(self):
        portfolio.app.config["ADMIN_USERNAME"] = self._saved_admin[0]
        portfolio.app.config["ADMIN_PASSWORD_HASH"] = self._saved_admin[1]

    def csrf_token(self, path="/"):
        html = self.client.get(path).get_data(as_text=True)
        match = re.search(r'name="csrf_token" value="([^"]+)"', html)
        self.assertIsNotNone(match, path)
        return match.group(1)

    def enable_admin(self):
        from werkzeug.security import generate_password_hash

        portfolio.app.config["ADMIN_USERNAME"] = "udit-admin"
        portfolio.app.config["ADMIN_PASSWORD_HASH"] = generate_password_hash("test-pass-123")

    def login_admin(self):
        self.enable_admin()
        token = self.csrf_token("/admin/login")
        response = self.client.post(
            "/admin/login",
            data={"username": "udit-admin", "password": "test-pass-123", "csrf_token": token},
        )
        self.assertEqual(response.status_code, 302)
        return response

    def inquiry_payload(self, **overrides):
        payload = {
            "name": "Priya Sharma",
            "email": "priya@example.com",
            "business": "Sharma Sweets",
            "project_type": "Business Website",
            "description": "I need a website for my sweet shop with menu, photos and an enquiry form.",
            "budget": "₹10,000 – ₹25,000",
            "features": "Contact form, Hindi + English",
            "deadline": "within 3 weeks",
            "reference_url": "https://example.com",
            "website": "",
            "csrf_token": self.csrf_token(),
        }
        payload.update(overrides)
        return payload

    def inquiry_count(self):
        connection = sqlite3.connect(os.environ["DATABASE_PATH"])
        try:
            return connection.execute("SELECT COUNT(*) FROM inquiries").fetchone()[0]
        finally:
            connection.close()

    def test_section_pages_have_unique_titles(self):
        titles = {}
        for path, needle in [
            ("/projects", "Projects |"),
            ("/services", "Freelance Services |"),
            ("/blog", "Blog |"),
            ("/contact", "Contact |"),
        ]:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, path)
            html = response.get_data(as_text=True)
            self.assertIn(needle, html)
            title = re.search(r"<title>(.*?)</title>", html, re.S).group(1)
            titles[path] = title
        self.assertEqual(len(set(titles.values())), len(titles))

    def test_blog_article_and_unknown_slug(self):
        response = self.client.get("/blog/python-variables-input-trap")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn("input() Trap", html)
        self.assertIn("Related articles", html)
        self.assertIn("min read", html)
        missing = self.client.get("/blog/no-such-article")
        self.assertEqual(missing.status_code, 404)

    def test_home_has_v2_interactive_markup(self):
        html = self.client.get("/").get_data(as_text=True)
        for marker in [
            'id="estimatorForm"', 'id="inquiryForm"', 'id="terminalForm"',
            'id="assistantPanel"', 'id="projectSearch"', 'id="projectTech"',
            'id="homeBlogSearch"', "Building Modern Digital Experiences",
            "Client feedback coming soon", "Portfolio Assistant",
            "Bareilly, Uttar Pradesh, India",
        ]:
            self.assertIn(marker, html)
        self.assertNotIn("lovable", html.lower())

    def test_inquiry_valid_stored_with_reference(self):
        before = self.inquiry_count()
        response = self.client.post("/project-inquiry", json=self.inquiry_payload())
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["ok"])
        self.assertRegex(data["reference"], r"^UB-\d{4}-[0-9A-F]{6}$")
        self.assertEqual(self.inquiry_count(), before + 1)

    def test_inquiry_invalid_rejected(self):
        before = self.inquiry_count()
        response = self.client.post(
            "/project-inquiry", json=self.inquiry_payload(email="bad", description="short")
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.inquiry_count(), before)

    def test_inquiry_honeypot_dropped(self):
        before = self.inquiry_count()
        response = self.client.post(
            "/project-inquiry", json=self.inquiry_payload(website="https://spam.example")
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.inquiry_count(), before)

    def test_admin_disabled_without_env(self):
        portfolio.app.config["ADMIN_USERNAME"] = ""
        portfolio.app.config["ADMIN_PASSWORD_HASH"] = ""
        response = self.client.get("/admin/login")
        self.assertEqual(response.status_code, 200)
        self.assertIn("not set up yet", response.get_data(as_text=True))
        dashboard = self.client.get("/admin")
        self.assertEqual(dashboard.status_code, 302)  # redirect to login

    def test_admin_login_wrong_and_right(self):
        self.enable_admin()
        token = self.csrf_token("/admin/login")
        wrong = self.client.post(
            "/admin/login",
            data={"username": "udit-admin", "password": "wrong", "csrf_token": token},
        )
        self.assertEqual(wrong.status_code, 401)
        self.login_admin()
        dashboard = self.client.get("/admin")
        self.assertEqual(dashboard.status_code, 200)
        self.assertIn("Owner Dashboard", dashboard.get_data(as_text=True))

    def test_admin_requires_auth(self):
        self.enable_admin()
        response = self.client.get("/admin")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/login", response.headers["Location"])

    def test_availability_toggle_reflected_in_hero(self):
        self.login_admin()
        token = self.csrf_token("/admin")
        self.client.post(
            "/admin/availability",
            data={"availability": "Booking freelance projects for January", "csrf_token": token},
        )
        html = self.client.get("/").get_data(as_text=True)
        self.assertIn("Booking freelance projects for January", html)
        # Restore the default for other tests.
        token = self.csrf_token("/admin")
        self.client.post(
            "/admin/availability",
            data={
                "availability": "Available for internships & freelance projects",
                "csrf_token": token,
            },
        )

    def test_admin_add_blog_post_appears(self):
        self.login_admin()
        token = self.csrf_token("/admin")
        response = self.client.post(
            "/admin/blog",
            data={
                "title": "My Admin Test Article",
                "category": "Flask",
                "tags": "Flask, Testing",
                "body": "This article was added from the admin dashboard during tests. "
                        "It proves database blog posts merge with built-in articles.",
                "csrf_token": token,
            },
        )
        self.assertEqual(response.status_code, 302)
        article = self.client.get("/blog/my-admin-test-article")
        self.assertEqual(article.status_code, 200)
        self.assertIn("My Admin Test Article", article.get_data(as_text=True))
        listing = self.client.get("/blog").get_data(as_text=True)
        self.assertIn("My Admin Test Article", listing)

    def test_security_headers_present(self):
        response = self.client.get("/")
        self.assertEqual(response.headers.get("X-Content-Type-Options"), "nosniff")
        self.assertEqual(response.headers.get("X-Frame-Options"), "SAMEORIGIN")
        self.assertIn("Content-Security-Policy", response.headers)
        self.assertIn("Referrer-Policy", response.headers)

    def test_sitemap_includes_blog_articles(self):
        sitemap = self.client.get("/sitemap.xml").get_data(as_text=True)
        self.assertIn("/blog/python-variables-input-trap", sitemap)
        self.assertIn("/projects", sitemap)
        self.assertIn("/services", sitemap)


if __name__ == "__main__":
    unittest.main()
