"""Configuration for Udit Bhardwaj's portfolio.

All secrets and deployment-specific values come from environment variables
(see .env.example). Never commit a real .env file to GitHub.

PF-03 (Phase 0 audit): the app must fail closed rather than run in
production with a missing or known development SECRET_KEY, and the
session cookie must be Secure by default on HTTPS/production hosts.
Local development is explicit: set APP_ENV=development (or FLASK_DEBUG=1)
to use the clearly-labelled development fallback secret.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

# Load local .env before reading any values below. Real host environment
# variables take precedence (load_dotenv does not override them).
load_dotenv(BASE_DIR / ".env")

_DEV_SECRET = "local-development-only-change-me"
_KNOWN_PLACEHOLDER_SECRETS = {
    _DEV_SECRET,
    "replace-with-a-long-random-secret",
    "paste-a-long-random-secret-here",
    "change-me",
    "changeme",
    "secret",
    "your-secret-key",
}
_PRODUCTION_ENVS = {"production", "prod", "staging"}
_DEVELOPMENT_ENVS = {"development", "dev", "local", "test", "testing"}
# Hosts that only ever serve this app publicly over HTTPS.
_HOSTED_ENV_MARKERS = ("VERCEL", "RENDER", "PYTHONANYWHERE_DOMAIN", "DYNO")
_MIN_PRODUCTION_SECRET_LENGTH = 32


def _normalised_env_name(env):
    return (env.get("APP_ENV") or env.get("FLASK_ENV") or "").strip().lower()


def is_production_env(env=None):
    """True for explicit production/staging, known HTTPS hosts, or an
    https:// SITE_URL. Plain local runs return False."""
    env = os.environ if env is None else env
    if _normalised_env_name(env) in _PRODUCTION_ENVS:
        return True
    if any(env.get(marker) for marker in _HOSTED_ENV_MARKERS):
        return True
    return (env.get("SITE_URL") or "").strip().lower().startswith("https://")


def is_explicit_development_env(env=None):
    """True only when the operator explicitly asked for local development."""
    env = os.environ if env is None else env
    if _normalised_env_name(env) in _DEVELOPMENT_ENVS:
        return True
    return (env.get("FLASK_DEBUG") or "").strip() == "1"


def resolve_secret_key(env=None):
    """Return a safe SECRET_KEY or raise RuntimeError (fail closed).

    - Production/staging/hosted/HTTPS: a real secret of at least 32
      characters is required; missing, placeholder or short values refuse
      to start instead of silently signing sessions with a known value.
    - Explicit local development: the labelled development fallback is
      allowed when no secret is set.
    - Anything else with no secret set also refuses to start, so a host
      that forgets its environment cannot quietly run insecurely.
    """
    env = os.environ if env is None else env
    secret = (env.get("SECRET_KEY") or "").strip()
    if is_production_env(env):
        if not secret or secret in _KNOWN_PLACEHOLDER_SECRETS:
            raise RuntimeError(
                "SECRET_KEY is missing or still a placeholder. Set a long "
                "random SECRET_KEY in the host environment before starting "
                "in production."
            )
        if len(secret) < _MIN_PRODUCTION_SECRET_LENGTH:
            raise RuntimeError(
                "SECRET_KEY is too short for production (minimum "
                f"{_MIN_PRODUCTION_SECRET_LENGTH} characters). Generate one "
                "with: python -c \"import secrets; "
                "print(secrets.token_urlsafe(48))\""
            )
        return secret
    if secret and secret not in _KNOWN_PLACEHOLDER_SECRETS:
        return secret
    if is_explicit_development_env(env):
        return _DEV_SECRET
    raise RuntimeError(
        "SECRET_KEY is not set. Set a long random SECRET_KEY, or set "
        "APP_ENV=development for explicit local development only."
    )


def resolve_cookie_secure(env=None):
    """Secure session cookie by default on HTTPS/production.

    COOKIE_SECURE=1 forces it on anywhere; in production/HTTPS it cannot
    be switched off by a stale COOKIE_SECURE=0. Plain local HTTP
    development keeps it off so login works on http://127.0.0.1.
    """
    env = os.environ if env is None else env
    if is_production_env(env):
        return True
    return (env.get("COOKIE_SECURE") or "").strip() == "1"


class Config:
    # Long random secret for session/CSRF signing. Fail closed in
    # production if missing/placeholder/short (see resolve_secret_key).
    SECRET_KEY = resolve_secret_key()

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

    # Session cookie flags. Secure is on by default in production/HTTPS
    # (see resolve_cookie_secure); HttpOnly + SameSite always.
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = resolve_cookie_secure()
    PERMANENT_SESSION_LIFETIME = 60 * 60 * 8  # 8 hours for admin login
