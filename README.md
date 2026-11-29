# AI Powered CRM

AI Powered CRM gives management, sales, and support a shared place to manage customer relationships. Teams use a common customer directory while retaining their own sales pipeline, follow-up queue, and ticket workflow.

## Why it exists

Customer details spread across inboxes, spreadsheets, and queues make it difficult to see who owns the next action or what a customer has already been told. The CRM brings that context into a single workspace. Its product vision is to give employees the records and evidence they need to follow through, with dedicated AI integration points that keep people in control of customer-facing decisions.

## Teams and business workflows

| Workspace | Who uses it | What they do |
| --- | --- | --- |
| Admin | Managers and CRM administrators | Manage employee accounts, roles, team workloads, settings, and activity logs. Review CRM totals, sales stages, and ticket status across teams. |
| Sales & Marketing | Account owners, sales staff, and marketing teams | Create and assign leads, classify them as Hot, Warm, or Cold, move them through pipeline stages, schedule dated follow-ups, and record customer notes. Review workload and conversion from the sales dashboard. |
| Support | Support staff and leads | Triage and assign tickets, set priority, update ticket status, track escalations, review customer history, and record internal comments. Monitor workload and changes through the support dashboard and ticket history. |

Customer profiles connect contact details, linked leads and tickets, and permitted interaction notes. Search, filtering, and ownership views help teams find customers and work in their queues.

## AI capabilities

The four workspaces share customer context and give each capability its own integration boundary and team permissions.

| Capability | Team | Workflow covered |
| --- | --- | --- |
| AI-Powered Customer Support | Support | Use approved business knowledge to answer routine enquiries. Send complex or sensitive cases to a support employee for review or response. |
| AI Investigation Agent | Support | Assemble complaint evidence from customer history, orders, payments, tickets, and conversations. Use retrieval-augmented generation (RAG) to reference policies and prepare findings for human review. |
| AI Lead Qualification & Nurturing | Sales & Marketing | Extract intent from enquiries, classify lead temperature, and recommend follow-ups. Hand approved email and notification actions to n8n. |
| Customer Sentiment & Churn Analysis | Sales & Marketing | Review conversations, reviews, and feedback for dissatisfaction, repeated complaints, and churn signals. Route relevant alerts to employees. |

These workflows can use the same customer identifier while retaining separate queues and outputs. A support handoff can provide context for a complaint investigation, and patterns from customer feedback can inform retention follow-ups for the account owner.

**v1.0 implementation.** The CRM workflows are operational. The AI workspaces expose role-protected status metadata and integration boundaries. Automated responses, RAG, scoring, churn detection, notifications, and n8n execution require a connected implementation.

## Architecture and security

React, JavaScript, Tailwind CSS, React Router, and Axios provide the browser interface. FastAPI, Pydantic, SQLAlchemy 2, and Alembic provide the REST API, validation, database access, and versioned migrations. PostgreSQL stores CRM records and their relationships.

The API checks roles and record access independently of the frontend. Admins can access all workspaces. Sales and support employees see records assigned to them and records in their team’s unassigned queue. Customer contact details are shared. Customer notes are scoped to their originating team and admins, and admin notes are shared across teams.

Sign-in issues short-lived JWT bearer tokens. Passwords are stored as Argon2 hashes. Role changes, password changes, and deactivation invalidate existing sessions. Keep environment files local, supply deployment-specific secrets, and isolate public demo accounts and data from production. See [Architecture](docs/architecture.md), [Database design](docs/database-design.md), and [Security](docs/security.md).

```text
backend/
  alembic/                  Database migrations
  app/
    core/                   Configuration, authentication and shared helpers
    database/               Database session and model registration
    modules/                CRM domain routers, models and services
      ai/                   Four independent AI integration packages
    seed.py                 Account and fictional record setup
  tests/                    API and access-control tests
frontend/
  src/                      Role-based React workspaces
docs/                       Architecture, data model and security notes
compose.yaml                Local PostgreSQL service
```

## Demonstration data

The demo seed creates five employees across all three roles, eight customers, eight leads spanning the seven pipeline stages, eight support tickets, and five follow-ups. Linked assignment changes, internal comments, customer interactions, and activity records illustrate how teams work with those records. Identities and contact details are fictional.

Use [Demo credentials](DEMO_CREDENTIALS.md) to explore the three workspaces in a separate development or demo database.

## Run locally

Prerequisites are Python 3.11+, Node.js 20.19+ or 22.12+, and PostgreSQL. The commands below use PowerShell from the repository root.

### Configure PostgreSQL and the API

Use the provided Compose service or create a dedicated database and user on an existing PostgreSQL server.

```powershell
Copy-Item .env.example .env
Copy-Item backend/.env.example backend/.env
```

Set a random `POSTGRES_PASSWORD` in the root `.env` if you use Compose. In `backend/.env`, update `DATABASE_URL` to match your database and credentials, and set `JWT_SECRET` to a unique random secret of at least 32 characters. Percent-encode any special characters in the database URL password. Leave `APP_ENVIRONMENT=production` for regular accounts. Set it to `development` or `demo` only for an isolated demo instance.

```powershell
docker compose up -d --wait db
python -m venv .venv
.\.venv\Scripts\python -m pip install -r backend/requirements-dev.txt
Set-Location backend
..\.venv\Scripts\python -m alembic upgrade head
```

On an existing PostgreSQL installation, skip the Compose command. Compose binds to loopback port 5432 by default. If it conflicts with another database, choose an unused host port and update the URL.

### Seed accounts

For a fresh demo database with `APP_ENVIRONMENT=development` or `demo`, run this from `backend`:

```powershell
..\.venv\Scripts\python -m app.seed --demo
```

For regular use, bootstrap an administrator with your own email and enter a unique password when prompted:

```powershell
..\.venv\Scripts\python -m app.seed --admin-email you@example.com
```

Repeated demo seeding leaves the existing demo records in place. Use a fresh isolated database when you want to reset the sample records and credentials.

### Start the services

From `backend`:

```powershell
..\.venv\Scripts\python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

From the repository root in a separate terminal:

```powershell
Set-Location frontend
npm ci
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Open the [CRM](http://127.0.0.1:5173/) or try the REST API in [Swagger UI](http://127.0.0.1:8000/docs). Swagger accepts an employee email and password. Its machine-readable definition is available at [OpenAPI JSON](http://127.0.0.1:8000/openapi.json).

For a frontend build, run `npm run build` in `frontend`. Serve `frontend/dist` over HTTPS, forward same-origin `/api` requests to FastAPI, and fall back to `index.html` for React routes.

## Test and check migrations

From `backend`:

```powershell
..\.venv\Scripts\python -m pytest -q
..\.venv\Scripts\python -m alembic check
```

Tests use temporary SQLite databases by default. To test PostgreSQL, set `CRM_TEST_DATABASE_URL` to an isolated test database. Its role must have permission to create schemas. The suite creates and removes one schema per test.

## Form & Field integration

AI Powered CRM and Form & Field are independent applications with separate databases. The integration model uses authenticated REST APIs to retrieve permitted customer and order information and authenticated webhooks to notify the CRM about relevant changes. The v1.0 CRM uses its own data and runs independently of Form & Field.
