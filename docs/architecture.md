# Architecture

The React client renders the role-based workspaces. Browser requests go to the same-origin `/api` prefix. Vite proxies that prefix to FastAPI during development. FastAPI authenticates the session, checks roles and record ownership, validates the request with Pydantic, and uses SQLAlchemy to query or update PostgreSQL. Alembic applies versioned database changes.

```mermaid
flowchart LR
  Browser["React workspaces"] --> API["FastAPI REST API"]
  API --> Access["JWT, roles and ownership"]
  Access --> Domains["CRM domain services"]
  Domains --> Database[("CRM PostgreSQL")]
  Access --> Boundaries["Four AI integration packages"]
```

## Domain responsibilities

Employee management covers accounts, activation, roles, and team workload. Customers provide the shared contact directory and permitted interaction history. Leads and follow-ups support the sales queue and pipeline. Tickets support triage, team assignment, internal comments, and activity history. The system module provides dashboards, organization settings, and the administrative activity log.

## AI integration contracts

| Backend package | Status endpoint | Team | Shared context |
| --- | --- | --- | --- |
| `customer_support` | `GET /api/ai/customer-support/status` | Support | Customer identity, tickets, and support history |
| `investigation` | `GET /api/ai/investigation/status` | Support | Customer and complaint records, with a boundary for order, payment, and policy evidence |
| `lead_qualification` | `GET /api/ai/lead-qualification/status` | Sales & Marketing | Customer identity, lead state, assignment, and dated follow-ups |
| `sentiment_churn` | `GET /api/ai/sentiment-churn/status` | Sales & Marketing | Permitted customer feedback and interaction history |

Packages live under `backend/app/modules/ai/` and each owns a router and status service. Admins can access all four. In v1.0 the REST endpoints return metadata and the client renders the associated workspaces. Data transfer, model calls, and automation require an integration behind the corresponding boundary.

## Form & Field

Form & Field and the CRM run independently and own separate data stores. An integration can resolve customers and orders through authenticated REST endpoints using explicitly granted access. Authenticated webhooks can send relevant events to the CRM. The design uses API contracts for data exchange and keeps each application's database private to that application.
