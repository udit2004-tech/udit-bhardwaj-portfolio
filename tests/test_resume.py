"""Resume PDF must stay current, ATS-readable and phone-free (owner decision)."""
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "static" / "resume" / "Udit-Bhardwaj-Resume.pdf"


@unittest.skipUnless(shutil.which("pdftotext"), "pdftotext not available")
class ResumePdfTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = subprocess.check_output(
            ["pdftotext", str(PDF), "-"], text=True)
        cls.info = subprocess.check_output(["pdfinfo", str(PDF)], text=True)

    def test_no_phone_number(self):
        self.assertIsNone(re.search(r"(?:\+91[ -]?)?[6-9]\d{9}", self.text))
        self.assertNotIn("phone", self.text.lower())
        self.assertNotIn("mobile", self.text.lower())

    def test_contact_email_and_linkedin(self):
        self.assertIn("ubtanu1234@gmail.com", self.text)
        self.assertIn("linkedin.com/in/udit-bhardwaj-91a560351", self.text)

    def test_verified_counts_and_status(self):
        for token in ("539", "162", "95", "220", "62", "Live Demo",
                      "38 guides", "14 roles", "Bareilly"):
            self.assertIn(token, self.text)

    def test_no_excluded_or_stale_content(self):
        for token in ("Local Worker", "SAMARTH", "Samadhan", "116 tests"):
            self.assertNotIn(token, self.text)

    def test_page_count_one_to_two(self):
        pages = int(re.search(r"Pages:\s+(\d+)", self.info).group(1))
        self.assertIn(pages, (1, 2))

    def test_contact_only_email_linkedin_links_separate(self):
        low = self.text.lower()
        contact = low.split("contact", 1)[1].split("professional links", 1)[0]
        self.assertIn("ubtanu1234@gmail.com", contact)
        self.assertIn("linkedin.com/in/udit-bhardwaj-91a560351", contact)
        self.assertNotIn("github.com/udit2004-tech", contact)
        self.assertNotIn("uditbhardwaj.pythonanywhere.com", contact)
        links = low.split("professional links", 1)[1].split("professional summary", 1)[0]
        self.assertIn("github.com/udit2004-tech", links)
        self.assertIn("uditbhardwaj.pythonanywhere.com", links)

    def test_currently_learning_skills_separate(self):
        low = self.text.lower()
        practical = low.split("technical skills", 1)[1].split("currently learning", 1)[0]
        for token in ("bootstrap", "postgresql", "power bi"):
            self.assertNotIn(token, practical)
        learning = low.split("currently learning", 1)[1].split("projects", 1)[0]
        for token in ("c,", "java", "bootstrap", "postgresql", "power bi"):
            self.assertIn(token, learning)

    def test_youtube_wording_verified_no_unsupported_claims(self):
        self.assertIn("original Hindi/Hinglish programming lessons", self.text)
        self.assertIn("Python course Parts 1-7", self.text)
        self.assertIn("English captions", self.text)
        for token in ("subscribers", "monetiz", "guaranteed exam", "views"):
            self.assertNotIn(token, self.text.lower())


if __name__ == "__main__":
    unittest.main()
