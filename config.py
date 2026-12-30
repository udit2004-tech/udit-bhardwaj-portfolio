"""Configuration for Udit Bhardwaj's portfolio.

All secrets and deployment-specific values come from environment variables
(see .env.example). Never commit a real .env file to GitHub.
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class Config:
    # Long random secret for session/CSRF signing. Set in production!
    SECRET_KEY = os.environ.get("SECRET_KEY", "local-development-only-change-me")

    # SQLite file path (default database). Ignored when DATABASE_URL is MySQL.
    DATABASE_PATH = os.environ.get(
        "DATABASE_PATH",
        "/tmp/portfolio.db" if os.environ.get("VERCEL")
        else str(BASE_DIR / "database" / "portfolio.db"),
    )

    # Optional: mysql://user:password@host:3306/dbname  (uses PyMySQL).
    # Leave empty to use SQLite, which is the tested default.
    DATABASE_URL = os.environ.get("DATABASE_URL", "")

    # Public site URL with no trailing slash, e.g.
    # https://uditbhardwaj.pythonanywhere.com  (used for canonical/sitemap).
    SITE_URL = os.environ.get("SITE_URL", "").rstrip("/")

    # Admin dashboard: only enabled when BOTH are set. There is no default
    # password. Generate a hash with:
    #   python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('your-password'))"
    ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "")
    ADMIN_PASSWORD_HASH = os.environ.get("ADMIN_PASSWORD_HASH", "")

    # Optional SMTP email notifications for contact/inquiry submissions.
    # If SMTP_HOST is empty, submissions are stored in the database only and
    # the site never claims an email was sent.
    SMTP_HOST = os.environ.get("SMTP_HOST", "")
    SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
    SMTP_USERNAME = os.environ.get("SMTP_USERNAME", "")
    SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")
    SMTP_FROM = os.environ.get("SMTP_FROM", "")
    SMTP_TO = os.environ.get("SMTP_TO", "")
    SMTP_USE_TLS = os.environ.get("SMTP_USE_TLS", "1") == "1"

    # Session cookie flags. Set COOKIE_SECURE=1 once the site runs on HTTPS.
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "0") == "1"
    PERMANENT_SESSION_LIFETIME = 60 * 60 * 8  # 8 hours for admin login
