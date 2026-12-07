# AgriCore Farm Management System

AgriCore is a web-based farm management platform for organizing day-to-day
agricultural operations. It brings farm teams, crop and field records,
activities, inventory, livestock, irrigation, and financial tracking together
in one workspace.

## Features

- **Farm operations:** Manage farms, fields, crops, activities, irrigation
  records, and livestock.
- **Inventory and finances:** Track stock movements, income, expenses, and
  farm-level reports. Activity and inventory costs can be linked to ledger
  entries.
- **Team management:** Assign farm roles and invite members with expiring,
  email-bound invitations.
- **Account security:** Manage profile and password settings, and optionally
  enable authenticator-app two-factor authentication with Google Authenticator
  and compatible apps.
- **Guided experience:** Use the public landing page, account tour, and
  release-versioned What's New panel.

## Technology

| Layer | Technologies |
| --- | --- |
| Frontend | Next.js, React, TypeScript, Tailwind CSS |
| Backend | FastAPI, Python, SQLAlchemy |
| Database | PostgreSQL |
| Schema migrations | Alembic |

The frontend communicates with the API through a same-origin `/backend-api`
proxy. Farm, field, and crop areas are entered in acres in the UI and converted
to hectares for the backend API and storage contract.

## Requirements

- Python 3.11 or newer
- Node.js 20.9 or newer and npm
- Docker with the Docker Compose plugin, or a PostgreSQL 16 instance

## Local development

### 1. Get the code and configure the environment

```bash
git clone https://github.com/MutieWachira/farm-management-system.git
cd farm-management-system
cp .env.example .env
```

Update `.env` with a local PostgreSQL password and a strong JWT signing key.
Generate a signing key with:

```bash
openssl rand -hex 32
```

The example environment file includes a `DATABASE_URL` that matches the
default local Compose database. If you change the database name, user, or
password, update the URL to match. URL-encode special characters in passwords.

### 2. Start PostgreSQL

The Compose file starts PostgreSQL only; the frontend and backend are run
separately during development.

```bash
docker compose up -d postgres
```

To stop the database later:

```bash
docker compose down
```

### 3. Install backend dependencies and migrate the database

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
```

Start the API from the `backend` directory:

```bash
uvicorn app.main:app --reload
```

The API is available at `http://127.0.0.1:8000`. Interactive API
documentation is available at `http://127.0.0.1:8000/docs`.

### 4. Install and start the frontend

In a second terminal, from the repository root:

```bash
cd frontend
npm ci
API_PROXY_TARGET=http://127.0.0.1:8000 npm run dev
```

Open `http://localhost:3000` in a browser. `API_PROXY_TARGET` is read by the
Next.js server; for a persistent local setting, add it to
`frontend/.env.local` and restart the frontend. The legacy
`NEXT_PUBLIC_API_URL` variable is also accepted as a fallback.

## Configuration

Backend settings are read from the repository-root `.env` file or the process
environment.

| Variable | Required | Description |
| --- | --- | --- |
| `DATABASE_URL` | Yes | SQLAlchemy PostgreSQL connection URL. |
| `JWT_SECRET_KEY` | Yes | Secret used to sign access and refresh tokens; use at least 32 characters. |
| `POSTGRES_DB` | For Compose | Database name; defaults to `agricore_db`. |
| `POSTGRES_USER` | For Compose | Database user; defaults to `agricore_user`. |
| `POSTGRES_PASSWORD` | For Compose | Local database password; Compose requires this value. |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | Access-token lifetime in minutes; defaults to `1440`. |
| `TOTP_ENCRYPTION_KEY` | No | Optional stable secret for encrypting authenticator secrets. If omitted, the JWT secret is used to derive the encryption key. |
| `API_PROXY_TARGET` | No | Backend base URL used by the Next.js proxy; defaults to `http://127.0.0.1:8000`. |

Keep the JWT secret—and the optional TOTP encryption key, if configured—stable
across restarts and deployments. Changing the encryption key makes previously
enrolled authenticator secrets unreadable.

## Database migrations

Apply all pending migrations from the `backend` directory:

```bash
alembic upgrade head
```

The migration history is maintained in [`backend/migrations/versions`](./backend/migrations/versions).

## Quality checks

Run backend tests from the `backend` directory:

```bash
venv/bin/python -m pytest
```

Run frontend checks from the `frontend` directory:

```bash
npm run lint
npm run build
```

## Repository layout

```text
backend/
  app/                 FastAPI routes, models, schemas, and services
  migrations/          Alembic configuration and database revisions
  tests/               Backend tests
frontend/
  app/                 Next.js routes and pages
  src/                 Shared components, API clients, and types
scripts/               Release tooling
CHANGELOG.md           Release history and unreleased changes
docker-compose.yml     Local PostgreSQL service
```

## Security

- Never commit `.env` files, production credentials, or authenticator setup
  keys.
- Use HTTPS in deployed environments.
- Authenticator secrets are encrypted before being stored in the database.
- Review the deployment's secret-management and database-backup procedures
  before enabling two-factor authentication for production accounts.

## Releases

See [CHANGELOG.md](./CHANGELOG.md) for release history and unreleased work.
Releases use Conventional Commit prefixes; `feat` creates a minor release,
`fix` and `perf` create patch releases, and breaking changes require `!` or a
`BREAKING CHANGE:` footer.