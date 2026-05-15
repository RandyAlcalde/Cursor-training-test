# Project instructions

## Source of truth
- Read BACKLOG.md before doing any work.
- Follow the current POC scope exactly.

## Missing inputs
- Before running or integrating anything, scan the codebase and list every missing:
  - API key
  - OAuth credential
  - database URL
  - storage credential
  - email provider credential
  - auth configuration
  - integration endpoint
  - callback URL
  - model/provider config
- If any required value is missing, STOP and ask me in a checklist.
- Never invent secrets, endpoints, tenants, client IDs, emails, usernames, or passwords.
- Never hardcode credentials.
- Never commit secrets.

## Local run
- Detect the real install, build, test, migrate, seed, and start commands from the repo.
- Create or update `.env.example` with every required environment variable.
- Create or update `docs/local-setup.md` with exact run steps.
- Create or update `docs/integrations-needed.md` listing what I still need to provide.
- Use terminal to install dependencies and run the app.
- Use browser tools to open the app, inspect UI, console, and network errors.
- Fix issues and rerun until the app boots and the primary happy path works.

## Reporting
- At the end always report:
  1. commands run
  2. files changed
  3. local URLs
  4. tests run
  5. blockers
6. exact values I still need to provide