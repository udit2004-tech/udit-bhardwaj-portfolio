#!/usr/bin/env python3
"""Build Udit Bhardwaj ATS resume PDF from verified portfolio facts.

Source of truth: projects_data.py registry (verified 2027-01-01) and the
certifications/skills listed on the portfolio. No phone number is included
by the owner's decision: contact methods are email + LinkedIn only; GitHub/portfolio are under a
separate Professional Links heading. C, Java, Bootstrap, PostgreSQL and
Power BI are Currently Learning, not practical skills.
Requires LibreOffice headless for HTML -> PDF conversion.
"""
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "static" / "resume" / "Udit-Bhardwaj-Resume.pdf"

HTML = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Udit Bhardwaj - Resume</title>
<style>
@page { size: A4; margin: 11mm 13mm; }
body { font-family: Arial, Helvetica, sans-serif; font-size: 9.8pt; line-height: 1.26; color: #111; margin: 0; }
h1 { font-size: 20pt; margin: 0 0 2pt 0; letter-spacing: .5pt; }
.headline { font-size: 10.5pt; font-weight: bold; margin: 0 0 4pt 0; }
.contact { font-size: 9.5pt; margin: 0 0 8pt 0; }
h2 { font-size: 11pt; text-transform: uppercase; border-bottom: 1.2pt solid #111; padding-bottom: 2pt; margin: 8pt 0 4pt 0; }
h3 { font-size: 10.5pt; margin: 7pt 0 1pt 0; }
.meta { font-size: 9.5pt; margin: 0 0 2pt 0; }
p { margin: 0 0 4pt 0; }
ul { margin: 1pt 0 4pt 14pt; padding: 0; }
li { margin-bottom: 1.5pt; }
a { color: #111; text-decoration: none; }
</style></head><body>
<h1>UDIT BHARDWAJ</h1>
<p class="headline">Python Full-Stack Developer | Django &amp; Flask | SQL | Software Development | AI Integration</p>
<p class="contact">Bareilly, Uttar Pradesh, India</p>
<h2>Contact</h2>
<p>Email: <a href="mailto:ubtanu1234@gmail.com">ubtanu1234@gmail.com</a><br>
LinkedIn: <a href="https://www.linkedin.com/in/udit-bhardwaj-91a560351/">linkedin.com/in/udit-bhardwaj-91a560351</a></p>
<h2>Professional Links</h2>
<p>GitHub: <a href="https://github.com/udit2004-tech">github.com/udit2004-tech</a><br>
Portfolio: <a href="https://uditbhardwaj.pythonanywhere.com/">uditbhardwaj.pythonanywhere.com</a></p>

<h2>Professional Summary</h2>
<p>BCA student at Future University, Bareilly, building complete, tested web applications with Python, Django, Flask, JavaScript and SQL. Developer of four tested products - an enterprise CRM, a Hindi-English everyday help platform, a food-surplus platform and this portfolio website - with 539 automated tests across 4 projects verified on 2 January 2027 (NEXORA CRM 162, Dukh Harta, Sukh Karta 95, Annapurna 220, Portfolio Website 62). Focused on honest status labels, tenant and role security, accessible responsive interfaces and documentation that matches the code.</p>

<h2>Technical Skills</h2>
<ul>
<li><b>Languages:</b> Python, JavaScript, SQL, HTML5, CSS3</li>
<li><b>Frameworks and APIs:</b> Django, Django REST Framework, Flask, REST APIs, Node.js / Express</li>
<li><b>Databases:</b> SQLite, MySQL basics, database design and management</li>
<li><b>Tools and deployment:</b> Git, GitHub, VS Code, Gunicorn, PythonAnywhere, Render, Vercel</li>
<li><b>Data and AI:</b> Data analysis, data visualization, Excel, machine learning fundamentals, AI integration with labelled fallbacks</li>
<li><b>Core CS:</b> Data structures, software engineering, computer networks</li>
</ul>
<h2>Currently Learning</h2>
<p>C, Java, Bootstrap, PostgreSQL, Power BI</p>

<h2>Projects</h2>
<h3>NEXORA CRM - Enterprise CRM (Django) - Live</h3>
<p class="meta">Django, Python, Django REST Framework, SQLite, JavaScript | 162 automated tests | <a href="https://nexoracrm.pythonanywhere.com/">nexoracrm.pythonanywhere.com</a> | <a href="https://github.com/udit2004-tech/nexora-crm">github.com/udit2004-tech/nexora-crm</a></p>
<ul>
<li>Multi-tenant CRM for leads, contacts, companies, deals, tasks, invoices, payments and a customer portal, with organisation-scoped data and a backend role-permission matrix.</li>
<li>WhatsApp click-to-chat (opens a chat; not automated messaging), Excel/CSV lead import with validation reporting, and per-invoice share links.</li>
<li>AI assistant clearly labelled live versus local fallback; security hardening verified locally in January 2027.</li>
</ul>
<h3>Dukh Harta, Sukh Karta - Hindi-English Everyday Help Platform (Flask) - Live</h3>
<p class="meta">Flask, Python, SQLite, JavaScript | 95 automated tests | <a href="https://dukharta.pythonanywhere.com/">dukharta.pythonanywhere.com</a> | <a href="https://github.com/udit2004-tech/dukh-harta-sukh-karta">github.com/udit2004-tech/dukh-harta-sukh-karta</a></p>
<ul>
<li>38 guides, 14 templates and 10 helplines, with scam checker, EMI and budget calculators, My Action Plan tracker and Guide Suniye read-aloud.</li>
<li>Hindi interface with English guide bodies, stated honestly on the site; scam results are explainable assessments, never safety guarantees.</li>
</ul>
<h3>Annapurna - Food Surplus and Rescue Platform (Flask) - Live Demo</h3>
<p class="meta">Flask, Python, SQLite, JavaScript, PWA | 220 automated tests | <a href="https://annapurna-ai-gamma.vercel.app/">annapurna-ai-gamma.vercel.app</a> (Live Demo, not production) | <a href="https://github.com/udit2004-tech/annapurna-ai">github.com/udit2004-tech/annapurna-ai</a></p>
<ul>
<li>Donation-to-delivery workflow across 14 roles: donor submission, food-safety screening, NGO matching, volunteer assignment and QR/OTP pickup verification.</li>
<li>Rescue-before-expiry alerts; demand forecasting trained on clearly labelled synthetic data; AI never presented as guaranteeing food safety.</li>
</ul>
<h3>Portfolio Website (Flask) - Live</h3>
<p class="meta">Flask, Python, SQLite, JavaScript, SEO | <a href="https://uditbhardwaj.pythonanywhere.com/">uditbhardwaj.pythonanywhere.com</a> | <a href="https://github.com/udit2004-tech/udit-bhardwaj-portfolio">github.com/udit2004-tech/udit-bhardwaj-portfolio</a></p>
<ul>
<li>Registry-driven project cards, verified counters and case studies, blog with SEO metadata, preliminary price estimator, and contact/project inquiry system with reference numbers.</li>
</ul>
<h3>CodeAlpha Web Scraping and Data Visualization (Python) - GitHub</h3>
<p class="meta">Python | <a href="https://github.com/udit2004-tech/CodeAlpha_web-scraping">github.com/udit2004-tech/CodeAlpha_web-scraping</a> | <a href="https://github.com/udit2004-tech/CodeAlpha_data_visualization">github.com/udit2004-tech/CodeAlpha_data_visualization</a></p>
<ul><li>Public Python projects for structured web-data collection and chart-based data presentation.</li></ul>
<h3>Udit Bhardwaj on YouTube - Educational Channel (Teaching)</h3>
<p class="meta"><a href="https://www.youtube.com/@UditBhardwaj-yl4mi">youtube.com/@UditBhardwaj-yl4mi</a></p>
<ul><li>Publishes original Hindi/Hinglish programming lessons (Python course Parts 1-7 and follow-up Shorts, plus Git/GitHub content) with English captions for BCA/B.Tech/MCA students. Teaching content, not a client project.</li></ul>

<h2>Experience</h2>
<h3>Employee - Cogent E Services, Full-time</h3>
<p class="meta">October 2023 - November 2024 | Bareilly, Uttar Pradesh, India</p>
<p>Employment as listed on LinkedIn. Detailed duties are not listed there and are therefore not claimed here.</p>

<h2>Education</h2>
<h3>Bachelor of Computer Applications (BCA) - Future University, Bareilly</h3>
<p class="meta">August 2024 - Present</p>

<h2>Internships and Certifications</h2>
<ul>
<li>AxonCore Technologies - Data Analyst Internship - Axonaspire Metrics - Issued Jun 2026</li>
<li>Intern at Sysslan IT Solutions - Sysslan IT Solutions - Issued May 2026 - Credential ID SYS-2025-INT-11473</li>
<li>Data Analysis Intern at Cognifyz IT Solutions Pvt. Ltd. - Cognifyz Internship Program - Issued May 2026 - Credential ID CTI/A1/C355380</li>
<li>ClinchEdge Global Services - ClinchEdge Global Services - Credential ID CG-0904-46</li>
<li>CODE ALPHA - CodeAlpha - Issued May 2026 - Credential ID CA/DF1/70338</li>
<li>IBM Certified Getting Started with AI - IBM - Issued Jan 2026</li>
<li>AI Innovative University - Future University Bareilly - Issued Mar 2026</li>
<li>ICMRI - Future University - Issued Mar 2026</li>
<li>UVACON - Future University - Issued Mar 2025</li>
</ul>
</body></html>
"""


def main() -> None:
    soffice = shutil.which("libreoffice") or shutil.which("soffice")
    if not soffice:
        raise SystemExit("LibreOffice is required to build the resume PDF")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        html = Path(tmp) / "Udit-Bhardwaj-Resume.html"
        html.write_text(HTML, encoding="utf-8")
        subprocess.run(
            [soffice, "--headless", "--convert-to", "pdf", "--outdir", tmp, str(html)],
            check=True, capture_output=True, text=True,
        )
        built = Path(tmp) / "Udit-Bhardwaj-Resume.pdf"
        shutil.copyfile(built, OUT)
    print(f"Wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
