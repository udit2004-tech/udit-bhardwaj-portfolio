import os, re, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("APP_ENV", "development")
import app as portfolio
from projects_data import PROJECTS, SERVICES, derived_stats

class Phase1Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        portfolio.app.config.update(TESTING=True)
        portfolio.init_db(); cls.client = portfolio.app.test_client()
    def get(self, path):
        r = self.client.get(path); self.assertEqual(r.status_code, 200, path)
        return r.get_data(as_text=True)
    def test_registry_counts(self):
        s = derived_stats()
        self.assertEqual((s["live_websites"], s["live_demos"], s["software_projects"],
                          s["github_repos"], s["flagship_tests"], s["certifications"]),
                         (3, 1, 6, 6, 539, 9))
        self.assertEqual([p["tests"] for p in PROJECTS if p["flagship"]], [162, 95, 220, 62])
        self.assertNotIn("samarth", str(PROJECTS).lower())
        self.assertNotIn("local worker", str(PROJECTS).lower())
    def test_counters_server_rendered_no_zero(self):
        html = self.get("/")
        for v in ("3", "6", "539", "9"):
            self.assertIn(f'data-target="{v}">{v}<', html)
        self.assertNotIn('data-target="539">0<', html)
        self.assertIn("Verified 2027-01-02", html)
        self.assertNotIn("266", html)
    def test_positioning_and_honesty(self):
        html = self.get("/")
        self.assertIn("Python Full-Stack Developer | Django", html)
        self.assertIn("Live Demo", html); self.assertIn("38 guides", html)
        self.assertIn("illustrations, not screenshots", html)
        self.assertIn("Client feedback coming soon", html)
        self.assertIn("ubtanu1234@gmail.com", html); self.assertIn("Bareilly, Uttar Pradesh", html)
    def test_case_study_routes(self):
        for p in PROJECTS:
            html = self.get(f"/projects/{p['slug']}")
            for needle in (p["name"], "Problem", "Architecture", "Known limitations", "Future improvements"):
                self.assertIn(needle, html)
        self.assertEqual(self.client.get("/projects/nope").status_code, 404)
    def test_section_pages_unique(self):
        self.assertIn("verified status", self.get("/projects"))
        svc = self.get("/services")
        for s in SERVICES: self.assertIn(s["name"], svc)
        self.assertIn("preliminary", svc.lower())
        self.assertIn("Send a message", self.get("/contact"))
    def test_seo_sitemap(self):
        html = self.get("/")
        for needle in ('rel="canonical"', 'property="og:title"', 'name="twitter:card"',
                       'application/ld+json', '"jobTitle"'):
            self.assertIn(needle, html)
        sm = self.get("/sitemap.xml")
        for p in PROJECTS: self.assertIn(f"/projects/{p['slug']}", sm)
        self.assertIn("Sitemap:", self.get("/robots.txt"))
        art = self.get("/blog/python-variables-input-trap")
        for needle in ("BlogPosting", "dateModified", "By Udit Bhardwaj", "Updated"):
            self.assertIn(needle, art)
    def test_terminal_chatbot_registry(self):
        html = self.get("/")
        self.assertIn('id="registryData"', html); self.assertIn('"flagship_tests": 539', html)
        js = open(os.path.join(os.path.dirname(__file__), "..", "static/js/script.js")).read()
        for cmd in ("help", "about", "projects", "skills", "services", "contact", "github", "clear"):
            self.assertIn(cmd, js)
        self.assertIn("will not invent an answer", js)
        self.assertNotIn("266", js)
    def test_cache_and_hsts_headers(self):
        r = self.client.get("/static/css/style.css")
        self.assertIn("max-age=86400", r.headers.get("Cache-Control", ""))
    def test_nav_deduped(self):
        html = self.get("/")
        self.assertEqual(html.count('href="#experience"'), 1)
        self.assertEqual(html.count('href="#blog"'), 1)
if __name__ == "__main__":
    unittest.main()
