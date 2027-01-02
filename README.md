# Udit Bhardwaj — Python Full-Stack Developer Portfolio

A complete, responsive personal portfolio website for **Udit Bhardwaj**, BCA student
(5th semester) at Future University, Bareilly — Python Full-Stack Developer | Django & Flask | SQL | Software Development | AI Integration.
Content is drawn from his verified LinkedIn profile, GitHub repositories and resume:
Experience (Cogent E Services, Oct 2023–Nov 2024) and verified certifications
(Data Analyst Internship, AxonCore Tech / Axonaspire Metrics, Jun 2026; Intern, Sysslan,
May 2026) are shown in the Education section. Phone number is intentionally not published; contact is by email. It is built to serve two goals at once:

1. **IT jobs and internships** — skills, education, resume download and real published projects.
2. **Freelance clients** — services, live demos and a working contact form.

Every button, link, menu, theme control and form on the site actually works.
There is no fake functionality and no invented experience, testimonials or achievements.

**Live projects featured:** [NEXORA CRM](https://nexoracrm.pythonanywhere.com/) ·
[Dukh Harta, Sukh Karta](https://dukharta.pythonanywhere.com/) · Annapurna (Live Demo) ·
[CodeAlpha Web Scraping](https://github.com/udit2004-tech/CodeAlpha_web-scraping) ·
[CodeAlpha Data Visualization](https://github.com/udit2004-tech/CodeAlpha_data_visualization) ·
[YouTube channel](https://www.youtube.com/@UditBhardwaj-yl4mi)

**Contact:** ubtanu1234@gmail.com ·
[LinkedIn](https://www.linkedin.com/in/udit-bhardwaj-91a560351/) ·
[GitHub](https://github.com/udit2004-tech)

---

## Features

- Premium futuristic design: dark navy background, cyan/purple gradients, glassmorphism cards
- Dark / light theme toggle, saved in the browser
- Responsive layout for mobile, tablet, laptop and desktop (CSS Grid + Flexbox + media queries)
- Animated hero with typing roles, animated verified counters and scroll-reveal animations
- Sections: Home, About, Technical Skills, Projects, Education, Services, Resume, Contact, Footer
- Project filtering (All / Web Apps / Python & Data / Live / Content) with real live, GitHub and LinkedIn links
- Resume PDF download and open-in-browser
- **Functional contact form** with a Flask backend:
  - Frontend validation in JavaScript **and** server-side validation in Python
  - Messages stored in SQLite with parameterized queries (SQL-injection safe)
  - CSRF token protection, honeypot spam trap and a simple per-IP rate limit
  - Works with JavaScript (fetch + JSON) and without it (normal form post)
  - Generic error messages — database details are never shown to visitors
- SEO: unique title, meta description, Open Graph + Twitter cards, JSON-LD `Person`
  structured data, `sitemap.xml`, `robots.txt`, semantic headings, image alt text
- Custom favicon, custom 404 page, accessible navigation (skip link, ARIA labels,
  visible focus states, `prefers-reduced-motion` support)
- Beginner-friendly, commented code — no build step, no frontend framework

## Project structure

```
udit-bhardwaj-portfolio/
├── app.py                  # Flask app: routes, validation, SQLite, security
├── requirements.txt        # Python packages (Flask, Gunicorn, python-dotenv)
├── Procfile                # Start command for Render-style hosts
├── .env.example            # Template for environment variables (copy to .env)
├── .gitignore              # Keeps .venv, .env and the database out of Git
├── README.md               # This file
├── templates/
│   ├── index.html          # The portfolio page (all sections)
│   └── 404.html            # Custom not-found / error page
├── static/
│   ├── css/style.css       # All styling, themes and responsive rules
│   ├── js/script.js        # Theme, menu, typing, filters, form, animations
│   ├── images/             # Project visuals, logos, favicon, social image
│   └── resume/
│       └── Udit-Bhardwaj-Resume.pdf
├── database/
│   └── .gitkeep            # portfolio.db is created here automatically
└── tests/
    ├── test_app.py         # Home, health, contact, sitemap, resume
    ├── test_security_p0.py # P0 security checks
    ├── test_phase1.py      # Phase 1 registry and counter checks
    └── test_resume.py      # Resume content checks
```

Routes: `GET /` · `POST /contact` · `GET /health` · `GET /sitemap.xml` · `GET /robots.txt`

---

## Run it locally

### 1. Install Python

Download Python 3.10 or newer from <https://www.python.org/downloads/>.
On Windows, tick **“Add python.exe to PATH”** during installation.
Check it worked:

```bash
python --version      # Windows
python3 --version     # macOS / Linux
```

### 2. Open the project in VS Code

Install VS Code from <https://code.visualstudio.com/>, then:

1. **File → Open Folder…** and select the `udit-bhardwaj-portfolio` folder.
2. Install the **Python** extension (Extensions icon → search “Python” → Install).
3. Open a terminal inside VS Code with **Terminal → New Terminal**.

### 3. Create a virtual environment and install packages

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell blocks activation, run this once, then activate again:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 4. (Optional) Local environment variables

```bash
cp .env.example .env        # macOS / Linux
copy .env.example .env      # Windows
```

Then edit `.env` and set a real `SECRET_KEY`. Generate one with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

### 5. Start the site

```bash
python app.py
```

Open <http://127.0.0.1:5000> in your browser. Stop the server with `Ctrl + C`.
For auto-reload while editing, set `FLASK_DEBUG=1` in `.env` (local only, never in production).

### 6. Run the tests

```bash
python -m unittest discover -s tests -v
```

The suite currently has 62 tests (verified 2027-01-02). The tests cover the home page, `/health`, a valid contact message being stored,
invalid input being rejected, CSRF and honeypot protection, the 404 page,
sitemap/robots and the resume download.

---

## Environment variables

| Variable | Purpose | Example |
|---|---|---|
| `SECRET_KEY` | Signs sessions/CSRF tokens. **Required in production (min 32 chars); app refuses to start without it there.** Local dev fallback only with `APP_ENV=development`. | long random string |
| `APP_ENV` | `production` on the host; `development` explicit local only | `production` |
| `DATABASE_PATH` | SQLite file for contact messages | `database/portfolio.db` |
| `SITE_URL` | Public URL used in sitemap/robots (no trailing slash) | `https://yourname.pythonanywhere.com` |
| `FLASK_DEBUG` | `1` enables local auto-reload. Never set in production | `0` |
| `PORT` | Port for `python app.py` locally | `5000` |

Never commit a real `.env` file — it is already listed in `.gitignore`.

---

## Upload to GitHub

1. Create a new **empty** repository on GitHub first, e.g. `udit-bhardwaj-portfolio`
   (do not add a README there, this project already has one).
2. In the project folder, run:

```bash
git init
git add .
git commit -m "Add premium Flask portfolio website"
git branch -M main
git remote add origin https://github.com/udit2004-tech/udit-bhardwaj-portfolio.git
git push -u origin main
```

3. Refresh the GitHub page — you should see `app.py`, `templates/`, `static/` and this README.
   The `.venv` folder, `.env` and database file are excluded by `.gitignore`, which is correct.

For later changes: `git add .` → `git commit -m "Describe the change"` → `git push`.

---

## Deployment guide

There are two kinds of hosting, and the difference matters for the contact form:

### Option A — Static hosting (GitHub Pages): page only, NO contact form backend

GitHub Pages serves HTML/CSS/JS files only. It cannot run Flask or SQLite, so the
contact form would have nowhere to save messages. Use it only if you accept losing
the form (visitors could still email you directly). The recommended path is Option B.

### Option B — Flask hosting (recommended): PythonAnywhere free

This keeps the contact form, database and health check working, and it is the same
platform already running NEXORA CRM and Dukh Harta, Sukh Karta.

1. Push the project to GitHub (steps above).
2. Log in to <https://www.pythonanywhere.com/> and open a **Bash console**.
3. Clone the repo and install packages into a virtualenv:

   ```bash
   git clone https://github.com/udit2004-tech/udit-bhardwaj-portfolio.git
   mkvirtualenv --python=/usr/bin/python3.10 portfolio-venv
   cd udit-bhardwaj-portfolio
   pip install -r requirements.txt
   ```

4. Go to the **Web** tab → **Add a new web app** → **Manual configuration** → Python 3.10.
5. Set the **virtualenv** path to `/home/<your-username>/.virtualenvs/portfolio-venv`.
6. Click the **WSGI configuration file** link and replace its contents with:

   ```python
   import os
   import sys

   project_home = '/home/<your-username>/udit-bhardwaj-portfolio'
   if project_home not in sys.path:
       sys.path.insert(0, project_home)

   os.environ['SECRET_KEY'] = 'paste-a-long-random-secret-here'
   os.environ['SITE_URL'] = 'https://<your-username>.pythonanywhere.com'
   os.environ['DATABASE_PATH'] = project_home + '/database/portfolio.db'

   from app import app as application
   ```

7. In the **Static files** section add: URL `/static/` → directory
   `/home/<your-username>/udit-bhardwaj-portfolio/static/`.
8. Click **Reload**, then open `https://<your-username>.pythonanywhere.com`.
9. Remember: free PythonAnywhere sites need the **“Run until 3 months from today”**
   extension click in the Web tab before they expire.

To update later: `cd ~/udit-bhardwaj-portfolio && git pull`, then Reload in the Web tab.

### Option C — Flask hosting alternative: Render

1. Push to GitHub, then on <https://render.com/> choose **New → Web Service** and connect the repo.
2. Build command: `pip install -r requirements.txt`
   Start command: `gunicorn app:app` (also in the included `Procfile`).
3. Add environment variables `SECRET_KEY` and `SITE_URL` in the Render dashboard.
4. **Warning:** Render's free filesystem is ephemeral — the SQLite file is wiped on
   redeploy/restart, so saved contact messages can be lost. PythonAnywhere keeps the
   file, which is why it is the primary recommendation for this site.

### Deployment testing (after any deploy)

- [ ] Home page loads over HTTPS with styling and images
- [ ] `https://your-site/health` returns `{"status":"ok", ... "db":"ok"}`
- [ ] Send yourself a test message through the contact form and see the thank-you note
- [ ] Download the resume PDF from the site
- [ ] Open a wrong URL (e.g. `/hello`) and see the custom 404 page
- [ ] Check `/sitemap.xml` and `/robots.txt` show your real domain
- [ ] Test on your phone: menu opens, filters work, theme toggle works

---

## Testing checklist (manual)

- [ ] Desktop, tablet and mobile layouts look correct; no horizontal scrolling
- [ ] Mobile menu opens/closes; every nav link jumps to the right section
- [ ] Dark/light toggle works and the choice survives a page refresh
- [ ] Typing roles animate; counters server-render 3 live / 6 software / 6 repos / 539 automated tests across 4 projects (NEXORA 162 + Dukh Harta 95 + Annapurna 220 + Portfolio Website 62; verified 2027-01-02)
- [ ] Each project filter shows the right cards and updates the count text
- [ ] Every Live Demo / GitHub / LinkedIn / YouTube link opens the real page
- [ ] Resume downloads as a PDF; “Open in Browser” also works
- [ ] Contact form: empty fields, bad email and short message show clear errors
- [ ] Valid message shows the thank-you note and is stored in `database/portfolio.db`
- [ ] Keyboard only: Tab reaches every link/button with a visible focus outline
- [ ] `python -m unittest discover -s tests -v` passes with no failures

## Editing your content

- **Text, projects, services:** `templates/index.html` (search for the section name).
- **Colors and layout:** variables at the top of `static/css/style.css`.
- **Resume:** replace `static/resume/Udit-Bhardwaj-Resume.pdf` with a newer PDF of the same name.
- **Project images:** replace the PNG files in `static/images/` keeping the same filenames.

## License / use

Personal portfolio of Udit Bhardwaj. Project names, logos and links belong to their
respective owners. The code structure may be reused for learning.

---

## Version 2 upgrade (Premium Futuristic IT Developer & Freelancing Portfolio)

V2 keeps every verified fact from v1 (Bareilly location, email-only contact,
only the NEXORA website link from LinkedIn, 6 projects, 9 certifications,
Cogent E Services experience, BCA at Future University Aug 2024–Present) and
adds a complete freelancing layer. Nothing is faked: no invented
testimonials, statistics, experience or proficiency percentages.

### Design system

Exact tokens in `static/css/style.css`: background `#080D1B`, secondary
`#111B32`, primary accent `#00D9FF`, secondary accent `#8B5CF6`, text
`#F8FAFC`, muted `#A7B2C5`, success `#22C55E`. Glassmorphism, neon
gradients, animated background orbs, a subtle CSS 3D orbit visual and hover
tilt in the hero, light mode, `prefers-reduced-motion` support and no
horizontal scrolling.

**Why custom CSS instead of Bootstrap?** The design is fully custom
(glassmorphism/neon), so Bootstrap would add download weight and class
conflicts without saving work. Custom CSS keeps the site fast, dependency
free and beginner-readable. Bootstrap skill status is honestly labelled
"Learning" in the Skills section.

**Profile photo:** no photo file exists yet, so the hero uses the channel
logo. To use a real photo, save it as `static/images/profile.jpg` and change
the hero `<img>` in `templates/index.html` (marked with an HTML comment) to
that file. Do not use a stock photo of another person.

### New sections and interactions

- **Navigation:** Home, About, Skills, Projects, Services, Experience,
  Resume, Blog, Contact, plus Hire Me and Download Resume buttons, sticky
  header, mobile menu, active-section highlighting, theme switcher.
- **Skills:** Programming / Frontend / Backend / Database / Tools / Other
  categories with working category filters, honest "Using in projects" /
  "Learning" labels and short descriptions. C, Java, Bootstrap, MySQL,
  Power BI and Computer Networks are labelled Learning.
- **Project explorer:** search box, category filter (Web Development,
  Python, Database, AI/ML, Academic, Freelance) and technology filter.
  Each card shows problem, solution, key features and honest status, with a
  case-study modal and image lightbox. The Freelance filter shows an honest
  empty state ("No freelance projects published yet — yours could be
  first") because no freelance client work is claimed.
- **Interactive terminal:** simulated commands `help`, `about`, `skills`,
  `projects`, `services`, `contact`, `clear`. It never executes
  operating-system commands.
- **Portfolio Assistant:** floating chat widget answering from a rule-based
  FAQ knowledge base in `static/js/script.js` (skills, projects, services,
  pricing, availability, resume, contact). It is honestly labelled as
  answering from this site's information; no external AI API is used, so no
  API key is needed and it works offline of any AI provider.
- **Animated genuine statistics:** 6 software projects, 3 live websites plus 1 live demo,
  9 certifications, 539 automated tests across 4 projects (NEXORA 162, Dukh Harta 95, Annapurna 220, Portfolio Website 62; verified 2027-01-02),
  6 public GitHub repos in the registry.
- **Scroll progress bar, back-to-top button, reveal animations, hover tilt.**

### Freelance services, estimator and inquiry system

- **9 services** (portfolio, business, landing page, company, responsive
  design, web application, redesign, maintenance, database integration),
  each with description, deliverables, technologies and a Request a Quote
  button that prefills the estimator and inquiry form.
- **Price estimator:** website type, pages, design complexity, extra
  features, backend, database and delivery preference produce an indicative
  INR range, complexity label and selected-requirements summary. Prices are
  configured in the `PRICING` object at the top of `static/js/script.js` —
  edit those numbers to change ranges. Indicative starting ranges:
  landing page ₹2,999–₹5,999, portfolio ₹3,999–₹7,999, business website
  ₹7,999–₹14,999, company website ₹12,999–₹24,999, web application
  ₹19,999–₹44,999, redesign ₹4,999–₹11,999, before pages/features/backend
  add-ons and design/delivery multipliers. Every estimate is labelled
  "estimate, not a binding quotation"; no payment is taken and no delivery
  date is promised automatically.
- **Project inquiry form:** name, email, optional business, project type,
  description, budget range, required features, preferred deadline and
  optional reference URL. Frontend + server validation, CSRF, honeypot,
  rate limiting, SQLite storage and a unique reference like `UB-2026-A1B2C3`
  shown on success.
- **9-step workflow timeline:** discussion → requirements → planning →
  design/prototype → development → testing → client review → delivery →
  maintenance.
- **Testimonials:** honest "Client feedback coming soon" card. Never add
  fake reviews; add genuine feedback only with the client's permission.

### Blog

- Built-in articles live in `blog_data.py` (6 original articles: Python
  variables/input trap, Git & GitHub workflow, Flask contact form with
  SQLite, SQL WHERE vs HAVING, BCA students starting AI, building NEXORA
  CRM lessons). Each has slug, category, date, computed reading time,
  excerpt, body (blank line = paragraph, `CODE:` block = code) and tags.
- Blog section on the home page and a full `/blog` page, both with search
  and category filtering. Article pages at `/blog/<slug>` include related
  articles, LinkedIn/X/WhatsApp share links and SEO/canonical metadata.
- Articles added in the admin dashboard are stored in the `blog_posts`
  table and merged into the listing, article view and sitemap.
- To edit a built-in article, change its dictionary in `blog_data.py` and
  restart/redeploy.

### Backend routes (v2)

```
GET  /                  Home (all sections)
GET  /projects          Projects title + auto-scroll to Projects
GET  /services          Services title + auto-scroll to Services
GET  /blog              Blog listing
GET  /blog/<slug>       Article page (404 for unknown slug)
GET  /contact           Contact title + auto-scroll to Contact
POST /contact           Contact message (form or JSON)
POST /project-inquiry   Freelance inquiry, returns reference number
GET  /admin/login       Owner login (env-gated, no default password)
GET  /admin             Owner dashboard
POST /admin/logout      Log out (CSRF-protected)
GET  /health            {"status":"ok","db":"ok"}
GET  /sitemap.xml       Includes blog article URLs
GET  /robots.txt        Disallows /admin
```

Files: `app.py` routes, `config.py` environment configuration, `db.py`
database layer, `blog_data.py` articles, templates in `templates/`
(`index.html`, `base.html`, `blog.html`, `article.html`, `admin.html`,
`admin_login.html`, `404.html`, `500.html`).

### Admin dashboard setup

The dashboard is **disabled until you set credentials** — there is no
default password and nothing to brute-force out of the box.

1. Generate a password hash locally (use a strong, unique password):
   ```bash
   python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('your-strong-password'))"
   ```
2. Set environment variables on your host (and in local `.env`):
   ```
   ADMIN_USERNAME=your-username
   ADMIN_PASSWORD_HASH=<the generated hash>
   COOKIE_SECURE=1
   ```
   The session cookie is Secure by default in production / on an https
   `SITE_URL` (a stale `COOKIE_SECURE=0` cannot disable it there), and
   always HttpOnly + SameSite=Lax. Admin login is rate-limited
   (5 failed attempts per IP per 10 minutes) and logout is POST+CSRF.
3. Restart/redeploy, open `/admin/login`, and sign in.

Dashboard features: message/inquiry/article counts, contact messages list,
project inquiries with reference and status (New/Contacted/Closed) you can
update, availability text editor (reflected immediately in the hero), and
an add-blog-article form. Project/service wording is edited in
`templates/index.html` to keep design consistent. All admin routes are
protected on the server and every admin form uses CSRF tokens. Passwords
are only ever stored as a Werkzeug hash in an environment variable, never
in code or the database.

### Email notifications (optional SMTP)

Submissions are always stored in the database. To also receive an email
for each contact message and inquiry, set:

```
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-address@gmail.com
SMTP_PASSWORD=<app password, not your normal password>
SMTP_FROM=your-address@gmail.com
SMTP_TO=you@example.com
SMTP_USE_TLS=1
```

For Gmail, create an App Password (Google Account → Security → App
passwords; requires 2-Step Verification). If SMTP is not configured or
sending fails, the submission is still stored and the site never claims an
email was sent. Check the admin dashboard for messages either way.

### Database: SQLite default, MySQL optional

SQLite (`database/portfolio.db`) is the default and fully tested path.
Tables: `contact_messages`, `inquiries`, `settings`, `blog_posts`.

MySQL support is implemented in `db.py`: set
`DATABASE_URL=mysql://user:password@host:3306/dbname` and the same
parameterized queries run through PyMySQL (listed in `requirements.txt`,
imported lazily). **Honest limit:** the MySQL path was implemented but not
live-tested without a MySQL server — create the database/user on your host,
set `DATABASE_URL`, restart, then verify `/health`, one contact message and
one inquiry before relying on it. Back up SQLite by copying the `.db` file;
back up MySQL with your host's tools or `mysqldump`.

### SEO, Search Console and analytics

- Unique title/description/canonical per route, Open Graph + Twitter cards,
  JSON-LD `Person` and `ProfessionalService`, semantic headings, alt text,
  lazy-loaded images, sitemap including blog articles, robots.txt.
- **Google Search Console:** add your deployed domain as a property, verify
  ownership (DNS TXT record or the HTML meta tag method — paste the meta tag
  into `templates/index.html` and `templates/base.html` heads), then submit
  `https://your-domain/sitemap.xml` under Sitemaps.
- **Privacy-conscious analytics (optional):** prefer a lightweight,
  cookie-free option such as Plausible or Cloudflare Web Analytics, or
  self-hosted Umami. Add their script tag before `</body>` only after
  deployment, and update the Content-Security-Policy in `app.py`
  (`script-src`) to allow that provider's domain. No analytics is bundled
  by default, so no visitor data is collected out of the box.
- **Custom domain + HTTPS:** point your domain's DNS to the host
  (PythonAnywhere: Web tab → add domain, then enable the free Let's Encrypt
  HTTPS certificate; Render: Settings → Custom Domains, HTTPS is automatic).
  Set `SITE_URL=https://your-domain` and `COOKIE_SECURE=1`, redeploy, and
  re-check `/sitemap.xml` shows the real domain.

### Security checklist

- [ ] `SECRET_KEY` is a long random value set only in host env vars
- [ ] `ADMIN_USERNAME` / `ADMIN_PASSWORD_HASH` set in env vars, strong password
- [ ] Secure session cookie on HTTPS (default in production); HttpOnly + SameSite=Lax
- [ ] `.env` never committed (covered by `.gitignore`)
- [ ] All SQL is parameterized (`db.py`); user input validated server-side
- [ ] CSRF tokens on contact, inquiry and every admin form
- [ ] Honeypot + per-IP rate limit on public forms
- [ ] Security headers sent (CSP, nosniff, frame options, referrer policy)
- [ ] SMTP uses an app password, stored only in env vars
- [ ] Generic error pages; database details never shown to visitors
- [ ] No phone number published; contact is email/form only

### SEO checklist

- [ ] `SITE_URL` set to the real deployed URL (canonical + sitemap correct)
- [ ] Unique titles/descriptions on /, /projects, /services, /blog, /contact
- [ ] Blog articles have descriptive slugs, excerpts and reading time
- [ ] Sitemap submitted in Google Search Console
- [ ] Open Graph image loads when the link is shared
- [ ] Images have alt text and lazy loading; page works on mobile

### Testing checklist (v2 additions)

- [ ] `python -m unittest discover -s tests -v` — all tests pass
- [ ] /projects, /services, /blog, /contact load with their own titles
- [ ] Blog search/filter works; an article page shows related articles
- [ ] Terminal: help/about/skills/projects/services/contact/clear respond
- [ ] Assistant answers skills/projects/pricing/contact; unknown question
      falls back to email/contact form honestly
- [ ] Estimator changes range/complexity; Request a Custom Quote prefills
      the inquiry description
- [ ] Service Request a Quote prefills estimator + inquiry project type
- [ ] Inquiry submits and shows a `UB-YYYY-XXXXXX` reference
- [ ] Project search + category + technology filters combine; Freelance
      filter shows the honest empty state
- [ ] Case-study modal and image lightbox open/close with keyboard (Esc)
- [ ] Admin: disabled message without env vars; wrong password rejected;
      correct login shows messages/inquiries; status update saves;
      availability change appears in hero; added blog post appears on /blog
- [ ] Resume preview loads (or fallback link works) and PDF downloads


## Phase 1 registry (deployed live 2027-01-01; counters updated 2027-01-02)

`projects_data.py` is the single registry driving project cards, counters,
case-study pages (`/projects/<slug>`), terminal/chatbot data and structured
data. Verified counts: 3 live websites, 1 live demo (Annapurna, data resets),
6 software projects, 6 public GitHub repos in the registry, 539 automated
tests across 4 projects (NEXORA 162 + Dukh Harta 95 + Annapurna 220 +
Portfolio Website 62), 9 certifications. SAMARTH-Road is omitted while paused; Local Worker
Finder is excluded (Deepa Pandey's project). Project visuals are illustrations,
not screenshots. Estimator ranges are preliminary and unconfirmed. Admin/SMTP
are unset live; Vercel demo form data may not persist. See
PORTFOLIO_CHANGELOG.md, PORTFOLIO_TEST_REPORT.md, PORTFOLIO_SEO_REPORT.md and
PORTFOLIO_ACCESSIBILITY_REPORT.md.
