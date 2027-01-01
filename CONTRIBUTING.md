# Contributing

Contributions are welcome. Please keep them small, honest and verifiable.

## Running the tests

```bash
python -m unittest discover -s tests -v
```

All tests must pass before a change is pushed. The suite currently has
62 tests (verified 2027-01-01).

## Rules

- **No secrets in commits.** Never commit real passwords, API keys,
  `SECRET_KEY` values, `.env` files or database files. Use `.env.example`
  placeholders only.
- **Verified stats only.** Do not add invented statistics, testimonials,
  partnerships or experience claims. Every number in the site, README or
  resume must come from a verified source (test run, live check or registry).
- **Every button must work.** No fake buttons, decorative controls, dummy
  links or misleading success messages.
- **Keep it simple.** Match the existing style; prefer small, focused changes
  over rewrites.
