# Security

- Supply the database URL and JWT signing secret through deployment environment settings. Keep real values out of example files, Git history, logs, and shared screenshots. Only placeholder environment files belong in the repository.
- The API stores Argon2 password hashes and validates signed, expiring JWTs. Tokens are sent as bearer credentials and stored in the browser's session storage. Account activation, role, and password changes invalidate earlier sessions.
- The API enforces role and assignment rules on every protected request. Admins have access to all workspaces. Team members can read and modify their permitted assignments and unassigned team work. Customer notes follow their team visibility.
- Run the deployed frontend and API behind HTTPS on the same origin. Keep the database private to the service, configure bounded sign-in rate limits at the proxy, and restrict access to operational logs and backups.
- Use `APP_ENVIRONMENT=production` for real users. Demo seeding is restricted to `development` and `demo`. Production authentication rejects the published demo password. Use a separate demo database, especially if demonstrating custom passwords.
- The repository excludes actual environment files, local credential exports, databases, dumps, logs, generated assets, sensitive uploads, and local IDE configuration. Review staged changes before publishing.
- If a deployment secret is exposed, revoke or rotate it at the issuing service and remove it from any affected Git history. Rotating the JWT signing secret invalidates tokens signed with the prior secret.
