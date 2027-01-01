"""
Udit Bhardwaj - Premium Futuristic IT Developer & Freelancing Portfolio (v2)
-----------------------------------------------------------------------------
Beginner-friendly Flask application. One file for routes, small helpers in
config.py (settings), db.py (SQLite/MySQL) and blog_data.py (articles).

Routes
    GET  /                  Portfolio home (all sections)
    GET  /projects          Same page, Projects title + auto-scroll
    GET  /services          Same page, Services title + auto-scroll
    GET  /blog              Blog listing page
    GET  /blog/<slug>       Single article page
    GET  /contact           Same page, Contact title + auto-scroll
    POST /contact           Save a contact message (form or JSON)
    POST /project-inquiry   Save a freelance project inquiry, returns reference
    GET  /admin/login       Owner login (only when env credentials are set)
    GET  /admin             Owner dashboard (messages, inquiries, settings)
    GET  /health            Health check for deployment platforms
    GET  /sitemap.xml       Search-engine sitemap (includes blog articles)
    GET  /robots.txt        Search-engine crawling rules

Configuration is read from environment variables (see .env.example).
Never commit a real SECRET_KEY, admin hash or SMTP password to GitHub.
"""

import json, os
import re
import secrets
import smtplib
import time
from collections import defaultdict, deque
from datetime import date
from email.message import EmailMessage
from functools import wraps

from dotenv import load_dotenv
from flask import (
    Flask,
    abort,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash

from blog_data import ARTICLES
from projects_data import POSITIONING, PROFILE, PROJECTS, SERVICES, derived_stats, project_by_slug
from config import Config
from db import Database

load_dotenv()

app = Flask(__name__)
app.config.from_object(Config)
# Environment may be set after import in tests/hosts; re-read key values.
# SECRET_KEY is deliberately excluded: config.resolve_secret_key() has
# already validated it (fail closed in production, PF-03) and a raw
# environment value must never bypass that check.
for _key in (
    "DATABASE_PATH", "DATABASE_URL", "SITE_URL",
    "ADMIN_USERNAME", "ADMIN_PASSWORD_HASH",
):
    if os.environ.get(_key):
        app.config[_key] = os.environ[_key].rstrip("/") if _key == "SITE_URL" else os.environ[_key]

DEFAULT_AVAILABILITY = "Available for internships & freelance projects"
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
URL_PATTERN = re.compile(r"^https?://[^\s]+\.[^\s]+$")

# Simple in-memory rate limit: at most 5 submissions per IP per 10 minutes.
RATE_LIMIT_MAX = 5
RATE_LIMIT_WINDOW_SECONDS = 600
_submissions = defaultdict(deque)

# PF-04: separate admin-login limiter. At most 5 failed attempts per IP
# per 10 minutes; a successful login clears the bucket. Kept apart from
# the public-form limiter so neither can lock out the other.
ADMIN_LOGIN_MAX_FAILURES = 5
ADMIN_LOGIN_WINDOW_SECONDS = 600
_admin_login_failures = defaultdict(deque)


def get_database():
    return Database(app.config["DATABASE_PATH"], app.config.get("DATABASE_URL", ""))


@app.context_processor
def inject_registry():
    return {"projects": PROJECTS, "services": SERVICES, "stats": derived_stats(),
            "profile": PROFILE, "positioning": POSITIONING, "positioning_json": json.dumps(POSITIONING), "registry_json": json.dumps({"projects": PROJECTS, "services": SERVICES, "stats": derived_stats(), "profile": PROFILE, "positioning": POSITIONING}),
            "is_ephemeral_demo": bool(os.environ.get("VERCEL"))}

def init_db():
    get_database().init_schema()


with app.app_context():
    try:
        init_db()
    except Exception:  # keep the site up; /health will report db error
        app.logger.exception("Database initialisation failed")


# --- Settings / availability -------------------------------------------------
def get_setting(key, default=""):
    try:
        row = get_database().fetchone(
            "SELECT setting_value FROM settings WHERE setting_key = ?", (key,)
        )
        return row["setting_value"] if row else default
    except Exception:
        app.logger.exception("Could not read setting %s", key)
        return default


def set_setting(key, value):
    db = get_database()
    existing = db.fetchone(
        "SELECT setting_key FROM settings WHERE setting_key = ?", (key,)
    )
    if existing:
        db.execute(
            "UPDATE settings SET setting_value = ? WHERE setting_key = ?",
            (value, key),
        )
    else:
        db.execute(
            "INSERT INTO settings (setting_key, setting_value) VALUES (?, ?)",
            (key, value),
        )


def availability_text():
    return get_setting("availability", DEFAULT_AVAILABILITY)


# --- Security helpers --------------------------------------------------------
def get_csrf_token():
    token = session.get("csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["csrf_token"] = token
    return token


def csrf_is_valid(submitted_token):
    expected = session.get("csrf_token", "")
    return bool(expected) and secrets.compare_digest(expected, submitted_token or "")


def rate_limited(ip_address):
    now = time.time()
    history = _submissions[ip_address]
    while history and history[0] <= now - RATE_LIMIT_WINDOW_SECONDS:
        history.popleft()
    if len(history) >= RATE_LIMIT_MAX:
        return True
    history.append(now)
    return False


def _prune_attempts(history, window_seconds):
    now = time.time()
    while history and history[0] <= now - window_seconds:
        history.popleft()
    return now


def admin_login_rate_limited(ip_address):
    """True when this IP already has too many recent failed logins."""
    history = _admin_login_failures[ip_address]
    _prune_attempts(history, ADMIN_LOGIN_WINDOW_SECONDS)
    return len(history) >= ADMIN_LOGIN_MAX_FAILURES


def record_admin_login_failure(ip_address):
    history = _admin_login_failures[ip_address]
    now = _prune_attempts(history, ADMIN_LOGIN_WINDOW_SECONDS)
    history.append(now)


def clear_admin_login_failures(ip_address):
    _admin_login_failures.pop(ip_address, None)


def wants_json():
    if request.is_json:
        return True
    return "application/json" in request.headers.get("Accept", "")


@app.after_request
def security_headers(response):
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault(
        "Permissions-Policy", "camera=(), microphone=(), geolocation=()"
    )
    response.headers.setdefault(
        "Content-Security-Policy",
        "default-src 'self'; script-src 'self' 'unsafe-inline'; "
        "style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
        "frame-src 'self'; object-src 'self'; base-uri 'self'; "
        "form-action 'self'",
    )
    if request.is_secure or app.config.get("SITE_URL", "").startswith("https://"):
        response.headers.setdefault("Strict-Transport-Security", "max-age=31536000")
    if request.path.startswith("/static/"):
        response.headers["Cache-Control"] = "public, max-age=86400"
    return response


# --- Validation --------------------------------------------------------------
def _clean(data, field, max_length):
    return (data.get(field) or "").strip()[:max_length]


def validate_contact(data):
    name = _clean(data, "name", 200)
    email = _clean(data, "email", 200)
    subject = _clean(data, "subject", 200)
    message = (data.get("message") or "").strip()
    if not name or len(name) > 80:
        return None, "Please enter your name (up to 80 characters)."
    if not email or len(email) > 120 or not EMAIL_PATTERN.match(email):
        return None, "Please enter a valid email address."
    if not subject or len(subject) > 120:
        return None, "Please enter a subject (up to 120 characters)."
    if len(message) < 10 or len(message) > 3000:
        return None, "Please write a message of 10 to 3000 characters."
    return {"name": name, "email": email, "subject": subject, "message": message}, None


PROJECT_TYPES = {
    "Personal Portfolio Website", "Business Website", "Landing Page",
    "Company Website", "Responsive Website Design", "Web Application",
    "Website Redesign", "Website Maintenance", "Database Integration",
    "CRM / Admin Dashboard", "Python Automation / Data", "Other",
}
BUDGET_RANGES = {
    "Under ₹5,000", "₹5,000 – ₹10,000", "₹10,000 – ₹25,000",
    "₹25,000 – ₹50,000", "Above ₹50,000", "Not sure yet",
}


def validate_inquiry(data):
    cleaned = {
        "name": _clean(data, "name", 200),
        "email": _clean(data, "email", 200),
        "business": _clean(data, "business", 200),
        "project_type": _clean(data, "project_type", 200),
        "description": (data.get("description") or "").strip(),
        "budget": _clean(data, "budget", 100),
        "features": _clean(data, "features", 1000),
        "deadline": _clean(data, "deadline", 100),
        "reference_url": _clean(data, "reference_url", 500),
    }
    if not cleaned["name"] or len(cleaned["name"]) > 80:
        return None, "Please enter your name (up to 80 characters)."
    if not cleaned["email"] or len(cleaned["email"]) > 120 or not EMAIL_PATTERN.match(cleaned["email"]):
        return None, "Please enter a valid email address."
    if cleaned["project_type"] not in PROJECT_TYPES:
        return None, "Please choose a project type."
    if len(cleaned["description"]) < 20 or len(cleaned["description"]) > 5000:
        return None, "Please describe your project in 20 to 5000 characters."
    if cleaned["budget"] and cleaned["budget"] not in BUDGET_RANGES:
        return None, "Please choose a valid budget range."
    if cleaned["reference_url"] and not URL_PATTERN.match(cleaned["reference_url"]):
        return None, "Reference website must be a valid http(s) URL."
    if len(cleaned["business"]) > 120 or len(cleaned["features"]) > 1000:
        return None, "One of the fields is too long. Please shorten it."
    return cleaned, None


def save_message(name, email, subject, message):
    get_database().execute(
        "INSERT INTO contact_messages (name, email, subject, message) VALUES (?, ?, ?, ?)",
        (name, email, subject, message),
    )


def make_reference():
    return "UB-%d-%s" % (date.today().year, secrets.token_hex(3).upper())


def save_inquiry(cleaned):
    reference = make_reference()
    get_database().execute(
        "INSERT INTO inquiries (reference, name, email, business, project_type, "
        "description, budget, features, deadline, reference_url) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            reference, cleaned["name"], cleaned["email"], cleaned["business"] or None,
            cleaned["project_type"], cleaned["description"],
            cleaned["budget"] or None, cleaned["features"] or None,
            cleaned["deadline"] or None, cleaned["reference_url"] or None,
        ),
    )
    return reference


def notify_by_email(subject, body):
    """Optional SMTP notification. Returns True only if an email was sent.

    If SMTP is not configured, returns False and the caller must not claim
    an email was sent - the submission is still safely stored.
    """
    host = app.config.get("SMTP_HOST") or os.environ.get("SMTP_HOST", "")
    if not host:
        return False
    try:
        message = EmailMessage()
        message["Subject"] = subject
        message["From"] = app.config.get("SMTP_FROM") or os.environ.get("SMTP_FROM", "")
        message["To"] = app.config.get("SMTP_TO") or os.environ.get("SMTP_TO", "")
        message.set_content(body)
        port = int(app.config.get("SMTP_PORT") or os.environ.get("SMTP_PORT", "587"))
        with smtplib.SMTP(host, port, timeout=10) as server:
            if app.config.get("SMTP_USE_TLS", True):
                server.starttls()
            username = app.config.get("SMTP_USERNAME") or os.environ.get("SMTP_USERNAME", "")
            if username:
                server.login(
                    username,
                    app.config.get("SMTP_PASSWORD") or os.environ.get("SMTP_PASSWORD", ""),
                )
            server.send_message(message)
        return True
    except Exception:
        app.logger.exception("SMTP notification failed (submission still stored)")
        return False


# --- Blog helpers ------------------------------------------------------------
def reading_time(body):
    words = len(re.findall(r"\S+", body or ""))
    return max(1, round(words / 200))


def normalise_article(article):
    item = dict(article)
    item["reading_time"] = reading_time(item.get("body", ""))
    item.setdefault("updated", item.get("date", ""))
    item.setdefault("author", "Udit Bhardwaj")
    if isinstance(item.get("tags"), str):
        item["tags"] = [t.strip() for t in item["tags"].split(",") if t.strip()]
    if not item.get("excerpt"):
        item["excerpt"] = (item.get("body", "")[:180]).strip() + "…"
    return item


def all_articles():
    articles = [normalise_article(a) for a in ARTICLES]
    try:
        rows = get_database().fetchall(
            "SELECT slug, title, category, excerpt, body, tags, created_at AS date "
            "FROM blog_posts ORDER BY created_at DESC, id DESC"
        )
        db_articles = [normalise_article(r) for r in rows]
    except Exception:
        app.logger.exception("Could not load admin blog posts")
        db_articles = []
    merged = db_articles + articles
    merged.sort(key=lambda a: str(a.get("date", "")), reverse=True)
    return merged


def find_article(slug):
    for article in all_articles():
        if article["slug"] == slug:
            return article
    return None


def article_blocks(body):
    blocks = []
    for chunk in re.split(r"\n\s*\n", (body or "").strip()):
        chunk = chunk.strip()
        if not chunk:
            continue
        if chunk.startswith("CODE:"):
            blocks.append({"type": "code", "text": chunk[5:].strip()})
        else:
            blocks.append({"type": "p", "text": chunk})
    return blocks


def slugify(title):
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return slug[:90] or "article"


# --- Page rendering ----------------------------------------------------------
PAGE_META = {
    "home": (
        "Udit Bhardwaj | Python Full-Stack Developer - Django, Flask, SQL",
        "Portfolio of Udit Bhardwaj, Python Full-Stack Developer (Django and Flask, SQL, AI integration) and BCA student at Future University, Bareilly, building live CRM, help-platform and food-rescue software. Available for internships and freelance projects.",
        "/", None,
    ),
    "projects": (
        "Projects | Udit Bhardwaj - Live Websites, CRM and Python Projects",
        "Verified projects by Udit Bhardwaj: NEXORA CRM and Dukh Harta live, Annapurna live demo, portfolio, CodeAlpha Python projects and YouTube teaching, with case studies, live and GitHub links.",
        "/projects", "projects",
    ),
    "services": (
        "Freelance Services | Udit Bhardwaj - Websites, Flask/Django Apps, Dashboards",
        "Freelance website and web-app development by Udit Bhardwaj in Bareilly: portfolio and business websites, landing pages, Flask/Django apps, CRM dashboards, redesign, maintenance and database integration.",
        "/services", "services",
    ),
    "contact": (
        "Contact | Udit Bhardwaj - Internships and Freelance Projects",
        "Contact Udit Bhardwaj in Bareilly, Uttar Pradesh by email or the contact form for internships, freelance website projects and collaboration.",
        "/contact", "contact",
    ),
}


def render_home(page="home", **extra):
    title, description, canonical_path, scroll_to = PAGE_META[page]
    context = {
        "csrf_token": get_csrf_token(),
        "page_title": title,
        "page_description": description,
        "canonical_path": canonical_path,
        "scroll_to": scroll_to,
        "availability": availability_text(),
        "articles": all_articles(),
        "site_url": app.config.get("SITE_URL", ""),
        "is_ephemeral_demo": bool(os.environ.get("VERCEL")),
    }
    context.update(extra)
    return render_template("index.html", **context)


@app.get("/")
def index():
    return render_home("home")


def _section_context(page):
    title, description, canonical_path, _ = PAGE_META[page]
    return {"csrf_token": get_csrf_token(), "page_title": title,
            "page_description": description, "canonical_path": canonical_path,
            "availability": availability_text(),
            "site_url": app.config.get("SITE_URL", ""),
            "is_ephemeral_demo": bool(os.environ.get("VERCEL"))}


@app.get("/projects")
def projects_page():
    return render_template("projects_page.html", **_section_context("projects"))


@app.get("/projects/<slug>")
def project_case_study(slug):
    project = project_by_slug(slug)
    if project is None:
        abort(404)
    base = app.config.get("SITE_URL") or request.url_root.rstrip("/")
    return render_template(
        "case_study.html", project=project,
        csrf_token=get_csrf_token(), availability=availability_text(),
        site_url=app.config.get("SITE_URL", ""),
        page_title=f"{project['name']} Case Study | Udit Bhardwaj",
        page_description=project["summary"],
        canonical_path=f"/projects/{slug}", project_url=f"{base}/projects/{slug}",
        is_ephemeral_demo=bool(os.environ.get("VERCEL")))


@app.get("/services")
def services_page():
    return render_template("services_page.html", **_section_context("services"))


@app.get("/contact")
def contact_page():
    return render_template("contact_page.html", **_section_context("contact"))


@app.get("/blog")
def blog_page():
    return render_template(
        "blog.html",
        csrf_token=get_csrf_token(),
        articles=all_articles(),
        availability=availability_text(),
        site_url=app.config.get("SITE_URL", ""),
        page_title="Blog | Udit Bhardwaj - Python, Flask, SQL and Web Development",
        page_description="Original technical articles by Udit Bhardwaj on Python, Flask, SQL, Git and GitHub, AI careers for BCA students and building real projects.",
        canonical_path="/blog",
    )


@app.get("/blog/<slug>")
def blog_article(slug):
    article = find_article(slug)
    if article is None:
        abort(404)
    related = [
        a for a in all_articles()
        if a["slug"] != slug and a["category"] == article["category"]
    ][:3]
    if len(related) < 3:
        related += [
            a for a in all_articles()
            if a["slug"] != slug and a not in related
        ][: 3 - len(related)]
    base = app.config.get("SITE_URL") or request.url_root.rstrip("/")
    return render_template(
        "article.html",
        csrf_token=get_csrf_token(),
        article=article,
        blocks=article_blocks(article["body"]),
        related=related,
        availability=availability_text(),
        site_url=app.config.get("SITE_URL", ""),
        article_url=f"{base}/blog/{slug}",
        page_title=f"{article['title']} | Udit Bhardwaj Blog",
        page_description=article["excerpt"],
        canonical_path=f"/blog/{slug}",
    )


# --- Form submissions --------------------------------------------------------
def _submission_guard(data):
    """Honeypot + CSRF + rate limit. Returns (kind, message, status) or None."""
    if (data.get("website") or "").strip():
        return "honeypot", None, 200
    if not csrf_is_valid(data.get("csrf_token")):
        return "error", "Your session expired. Please refresh the page and try again.", 400
    if rate_limited(request.remote_addr or "unknown"):
        return "error", "Too many submissions from this connection. Please try again later.", 429
    return None


@app.post("/contact")
def contact():
    data = request.get_json(silent=True) if request.is_json else request.form
    data = data or {}
    guard = _submission_guard(data)
    if guard:
        kind, message, status = guard
        if kind == "honeypot":
            message = "Thank you. Your message has been sent."
            if wants_json():
                return jsonify(ok=True, message=message)
            return render_home("contact", form_success=message)
        if wants_json():
            return jsonify(ok=False, message=message), status
        return render_home("contact", form_error=message), status

    cleaned, error = validate_contact(data)
    if error:
        if wants_json():
            return jsonify(ok=False, message=error), 400
        return render_home("contact", form_error=error), 400

    try:
        save_message(cleaned["name"], cleaned["email"], cleaned["subject"], cleaned["message"])
    except Exception:
        app.logger.exception("Could not save a contact message")
        message = "Sorry, your message could not be saved. Please email me directly."
        if wants_json():
            return jsonify(ok=False, message=message), 500
        return render_home("contact", form_error=message), 500

    notify_by_email(
        f"Portfolio contact: {cleaned['subject']}",
        f"From: {cleaned['name']} <{cleaned['email']}>\n\n{cleaned['message']}",
    )
    success = "Thank you. Your message has been sent. I will reply by email."
    if wants_json():
        return jsonify(ok=True, message=success)
    return render_home("contact", form_success=success)


@app.post("/project-inquiry")
def project_inquiry():
    data = request.get_json(silent=True) if request.is_json else request.form
    data = data or {}
    guard = _submission_guard(data)
    if guard:
        kind, message, status = guard
        if kind == "honeypot":
            message = "Thank you. Your project inquiry has been received."
            if wants_json():
                return jsonify(ok=True, message=message, reference=None)
            return render_home("services", inquiry_success=message)
        if wants_json():
            return jsonify(ok=False, message=message), status
        return render_home("services", inquiry_error=message), status

    cleaned, error = validate_inquiry(data)
    if error:
        if wants_json():
            return jsonify(ok=False, message=error), 400
        return render_home("services", inquiry_error=error), 400

    try:
        reference = save_inquiry(cleaned)
    except Exception:
        app.logger.exception("Could not save a project inquiry")
        message = "Sorry, your inquiry could not be saved. Please email me directly."
        if wants_json():
            return jsonify(ok=False, message=message), 500
        return render_home("services", inquiry_error=message), 500

    notify_by_email(
        f"New project inquiry {reference}: {cleaned['project_type']}",
        "Reference: %s\nFrom: %s <%s>\nBusiness: %s\nBudget: %s\n\n%s"
        % (reference, cleaned["name"], cleaned["email"],
           cleaned["business"] or "-", cleaned["budget"] or "-",
           cleaned["description"]),
    )
    success = (
        "Thank you. Your project inquiry has been received. "
        f"Your reference number is {reference}. I will reply by email."
    )
    if wants_json():
        return jsonify(ok=True, message=success, reference=reference)
    return render_home("services", inquiry_success=success, inquiry_reference=reference)


# --- Admin -------------------------------------------------------------------
def admin_enabled():
    username = app.config.get("ADMIN_USERNAME") or os.environ.get("ADMIN_USERNAME", "")
    password_hash = app.config.get("ADMIN_PASSWORD_HASH") or os.environ.get("ADMIN_PASSWORD_HASH", "")
    return bool(username and password_hash), username, password_hash


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login"))
        return view(*args, **kwargs)
    return wrapped


@app.get("/admin/login")
def admin_login():
    enabled, _, _ = admin_enabled()
    if session.get("admin_logged_in"):
        return redirect(url_for("admin_dashboard"))
    return render_template(
        "admin_login.html", csrf_token=get_csrf_token(), admin_enabled=enabled,
        page_title="Admin Login | Udit Bhardwaj Portfolio",
    )


@app.post("/admin/login")
def admin_login_submit():
    enabled, username, password_hash = admin_enabled()
    if not enabled:
        return render_template(
            "admin_login.html", csrf_token=get_csrf_token(), admin_enabled=False,
            page_title="Admin Login | Udit Bhardwaj Portfolio",
        ), 503
    if not csrf_is_valid(request.form.get("csrf_token")):
        return render_template(
            "admin_login.html", csrf_token=get_csrf_token(), admin_enabled=True,
            error="Your session expired. Please try again.",
            page_title="Admin Login | Udit Bhardwaj Portfolio",
        ), 400
    ip_address = request.remote_addr or "unknown"
    if admin_login_rate_limited(ip_address):
        return render_template(
            "admin_login.html", csrf_token=get_csrf_token(),
            error="Too many failed login attempts. Please wait 10 minutes and try again.",
            page_title="Admin Login | Udit Bhardwaj Portfolio",
        ), 429
    supplied_user = (request.form.get("username") or "").strip()
    supplied_password = request.form.get("password") or ""
    if secrets.compare_digest(supplied_user, username) and check_password_hash(
        password_hash, supplied_password
    ):
        clear_admin_login_failures(ip_address)
        session.clear()
        session["admin_logged_in"] = True
        session.permanent = True
        get_csrf_token()
        return redirect(url_for("admin_dashboard"))
    record_admin_login_failure(ip_address)
    return render_template(
        "admin_login.html", csrf_token=get_csrf_token(), admin_enabled=True,
        error="Invalid username or password.",
        page_title="Admin Login | Udit Bhardwaj Portfolio",
    ), 401


@app.post("/admin/logout")
def admin_logout():
    # PF-04: POST + CSRF only, so another site cannot log the owner out
    # with a plain link/image (GET logout was CSRF-able).
    if not csrf_is_valid(request.form.get("csrf_token")):
        abort(400)
    session.clear()
    return redirect(url_for("admin_login"))


@app.get("/admin")
@admin_required
def admin_dashboard():
    db = get_database()
    messages = db.fetchall(
        "SELECT * FROM contact_messages ORDER BY id DESC LIMIT 100"
    )
    inquiries = db.fetchall("SELECT * FROM inquiries ORDER BY id DESC LIMIT 100")
    posts = db.fetchall("SELECT * FROM blog_posts ORDER BY id DESC LIMIT 100")
    return render_template(
        "admin.html",
        csrf_token=get_csrf_token(),
        messages=messages,
        inquiries=inquiries,
        posts=posts,
        availability=availability_text(),
        counts={
            "messages": len(messages),
            "inquiries": len(inquiries),
            "new_inquiries": sum(1 for i in inquiries if i["status"] == "New"),
            "articles": len(all_articles()),
        },
        page_title="Admin Dashboard | Udit Bhardwaj Portfolio",
    )


@app.post("/admin/inquiry-status")
@admin_required
def admin_inquiry_status():
    if not csrf_is_valid(request.form.get("csrf_token")):
        abort(400)
    status = request.form.get("status", "")
    reference = request.form.get("reference", "")
    if status not in {"New", "Contacted", "Closed"}:
        abort(400)
    get_database().execute(
        "UPDATE inquiries SET status = ? WHERE reference = ?", (status, reference)
    )
    return redirect(url_for("admin_dashboard"))


@app.post("/admin/availability")
@admin_required
def admin_availability():
    if not csrf_is_valid(request.form.get("csrf_token")):
        abort(400)
    text = (request.form.get("availability") or "").strip()[:160]
    if text:
        set_setting("availability", text)
    return redirect(url_for("admin_dashboard"))


@app.post("/admin/blog")
@admin_required
def admin_add_blog():
    if not csrf_is_valid(request.form.get("csrf_token")):
        abort(400)
    title = (request.form.get("title") or "").strip()[:200]
    category = (request.form.get("category") or "").strip()[:80] or "Web Development"
    body = (request.form.get("body") or "").strip()
    tags = (request.form.get("tags") or "").strip()[:200]
    if not title or len(body) < 50:
        abort(400)
    slug = slugify(title)
    base_slug, counter = slug, 2
    while find_article(slug):
        slug = f"{base_slug}-{counter}"
        counter += 1
    excerpt = re.sub(r"\s+", " ", body)[:180].strip() + "…"
    get_database().execute(
        "INSERT INTO blog_posts (slug, title, category, excerpt, body, tags, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (slug, title, category, excerpt, body, tags, date.today().isoformat()),
    )
    return redirect(url_for("blog_article", slug=slug))


# --- Health / SEO ------------------------------------------------------------
@app.get("/health")
def health():
    try:
        get_database().ping()
        return jsonify(status="ok", service="Udit Bhardwaj Portfolio", db="ok")
    except Exception:
        app.logger.exception("Health check database failure")
        return jsonify(status="error", db="error"), 500


@app.get("/sitemap.xml")
def sitemap():
    base = app.config.get("SITE_URL") or request.url_root.rstrip("/")
    urls = ["/", "/projects", "/services", "/blog", "/contact"] + [f"/projects/{p['slug']}" for p in PROJECTS]
    urls += [f"/blog/{a['slug']}" for a in all_articles()]
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for path in urls:
        priority = "1.0" if path == "/" else "0.8"
        lines.append(
            f"  <url><loc>{base}{path}</loc><changefreq>monthly</changefreq>"
            f"<priority>{priority}</priority></url>"
        )
    lines.append("</urlset>")
    return app.response_class("\n".join(lines) + "\n", mimetype="application/xml")


@app.get("/robots.txt")
def robots():
    base = app.config.get("SITE_URL") or request.url_root.rstrip("/")
    text = (
        "User-agent: *\nAllow: /\nDisallow: /admin\n"
        f"Sitemap: {base}/sitemap.xml\n"
    )
    return app.response_class(text, mimetype="text/plain")


@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404


@app.errorhandler(500)
def server_error(error):
    app.logger.exception("Unhandled server error")
    if wants_json():
        return jsonify(ok=False, message="Something went wrong. Please try again."), 500
    return render_template("500.html"), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host="127.0.0.1", port=port, debug=debug)
