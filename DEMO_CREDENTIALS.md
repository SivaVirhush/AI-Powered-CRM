# Demo credentials

These credentials are public and intended for a dedicated development or demo database.

1. Configure the API using [Run locally](README.md#run-locally) and set `APP_ENVIRONMENT=development` or `demo` in `backend/.env`.
2. Migrate a fresh database and run `python -m app.seed --demo` from `backend` with the virtual environment active.
3. Start the API and frontend, then open the [CRM sign-in](http://127.0.0.1:5173/).

| Role | Email | Demo password |
| --- | --- | --- |
| Admin | `admin@example.com` | `CRM-Demo-Only-v1!` |
| Sales & Marketing | `maya@example.com` or `alex@example.com` | `CRM-Demo-Only-v1!` |
| Support | `jordan@example.com` or `sam@example.com` | `CRM-Demo-Only-v1!` |

A fresh demo database uses the credentials above. Existing accounts retain their passwords when seeding is repeated. The API stores Argon2 hashes, blocks demo seeding in production, and rejects the public demo password in production. Use unique credentials and a separate database for real users.
