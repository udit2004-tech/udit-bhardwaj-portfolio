# Changelog

## Phase 5 — GitHub remediation (2027-01-01, local prep)

- Added MIT License (`LICENSE`).
- Added GitHub Actions CI (`.github/workflows/ci.yml`): Python 3.10,
  installs dependencies, runs the full test suite on push/PR to `main`.
- Added `CONTRIBUTING.md`, `SECURITY.md` and `.dockerignore`.
- Fixed `.env.example`: `SMTP_TO` placeholder is now `you@example.com`
  (was a real email address).
- README: flagship test total corrected to 442 (NEXORA 146 + Dukh Harta 95
  + Annapurna 201); portfolio's own suite is 62 tests; test-file tree lists
  all four test files.

## Phase 1 — Corrections (2027-01-01)

- 62 tests in the portfolio suite (verified 2027-01-01).
- Corrected repo count to 6 and PostgreSQL to "Currently Learning".
- Vercel demo redeployed to the corrected Phase 1 build.

See `PORTFOLIO_CHANGELOG.md` for the full Phase 1 detail.
