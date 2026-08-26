# Impact Giving

Impact Giving is a platform designed to connect donors with charitable organizations which provide measurable, community-centered information about the real impact of their contributions.

This repository contains the fullstack application and infrastructure for the Impact Giving project.

## Project Status

Application features are being developed incrementally

## Development Requirements

The following software is required for local development:

* Docker Desktop
* WSL 2 (on Windows)
* Python 3.13–3.14
* `uv`


## Initial Setup

### 1. Clone the repository

```bash
git clone git@github.com:rhett1893/impact_giving.git
cd impact_giving
```

### 2. Create the environment file

Copy:

```text
.env.example
```

to:

```text
.env
```

The `.env` file contains local development configuration and should **never be committed to Git**.

### 3. Start the infrastructure

From the project root:

```bash
docker compose up -d
```

This starts:

* PostgreSQL
* Redis
* FastAPI backend

Check the running containers:

```bash
docker ps
```

---

## Backend Development

The backend is located in:

```text
backend/
```

Python dependencies are managed with [`uv`](https://docs.astral.sh/uv/).

From the backend directory:

```bash
cd backend
```

To run with docker:

```bash
docker compose up -d backend
```

---

## API Checks

Once the backend is running, the basic health endpoint is available at:

```text
http://localhost:8000/health
```

Expected response:

```json
{
  "status": "healthy"
}
```

The database health endpoint is:

```text
http://localhost:8000/health/database
```

Expected response:

```json
{
  "database": 1
}
```

The database health endpoint confirms that the FastAPI application can successfully communicate with PostgreSQL.

---

## Database

PostgreSQL runs through Docker Compose.

The development database is:

```text
Database: impact_giving
User:     impact_user
Host:     localhost
Port:     5432
```

The PostgreSQL container is named:

```text
impact-giving-postgres
```

Redis runs on:

```text
localhost:6379
```

and the Redis container is named:

```text
impact-giving-redis
```

---

## Database Migrations

Database schema changes are managed with **Alembic**.

Alembic configuration is located in:

```text
backend/alembic/
```

### Check the current migration

From `backend/`:

```bash
uv run alembic current
```

### Create a migration

After modifying a SQLAlchemy model:

```bash
uv run alembic revision --autogenerate -m "describe the change"
```

Always inspect generated migrations before applying them.

### Apply migrations

```bash
uv run alembic upgrade head
```

### Roll back one migration

```bash
uv run alembic downgrade -1
```

### Migration philosophy

Migrations should be:

1. Generated from intentional model changes
2. Inspected before being applied
3. Tested locally
4. Committed to Git

Migration files are part of the source code and should be committed to the repository.

---

## Docker Services

The development environment currently consists of:

```text
                    Docker Compose
                         │
          ┌──────────────┼──────────────┐
          │              │              │
          ▼              ▼              ▼
      PostgreSQL       Redis         FastAPI
       :5432           :6379          :8000
```

Within the Docker Compose network, services communicate using their service names rather than `localhost`.

For example, the backend connects to PostgreSQL using:

```text
postgres:5432
```

rather than:

```text
localhost:5432
```

---

## Stopping the Environment


To stop the containers while preserving their database volumes:

```bash
docker compose down
```

To remove the development database volume as well:

```bash
docker compose down -v
```

**Warning:** `docker compose down -v` deletes the local PostgreSQL data volume.

---


## License

See [`LICENSE`](LICENSE).
