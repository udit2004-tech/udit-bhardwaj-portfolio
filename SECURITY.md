# Security Policy

## Reporting a vulnerability

Please report security vulnerabilities **privately** — do not open a public
issue. Email the maintainer at the address listed on the portfolio contact
page, describing the issue and how to reproduce it. You will receive a
reply and a fix will be worked on before any public disclosure.

Do not include any real passwords, keys or other secrets in your report.

## Notes

- The admin login is disabled unless admin credentials are set through
  environment variables; there are no default or demo admin credentials.
- No secrets are stored in this repository. Configuration uses environment
  variables; see `.env.example` for placeholders only.
- Session/CSRF signing requires a `SECRET_KEY` of at least 32 characters in
  production; the app refuses to start without one.
