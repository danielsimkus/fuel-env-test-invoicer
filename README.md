# Invoicer

Draft invoices, then issue them in the background. A Django 6 app; issuing is a Celery task (it totals the line items, numbers the invoice and stamps it), and Celery beat flags issued invoices that went past their due date.

## Stack

- Python 3.12+, [uv](https://docs.astral.sh/uv/)
- Django 6.1 on PostgreSQL 16
- Celery 5 with Redis 7 as the broker (worker + beat)

## Services

```sh
docker compose up -d        # Postgres (user/password/db: invoicer) and Redis
```

The `invoicer` role needs `CREATEDB`: the test suite creates and drops its own `test_invoicer` database (the compose Postgres user is a superuser, so this is covered there).

## Setup

```sh
uv sync
cp .env.example .env
uv run ./manage.py migrate
uv run ./manage.py seed_demo      # three draft invoices
```

## Run

Three processes:

```sh
uv run ./manage.py runserver 8000
uv run celery -A invoicer worker --loglevel=info
uv run celery -A invoicer beat --loglevel=info
```

Open http://localhost:8000 and press **Issue** on a draft: it turns `queued`, then the worker issues it within a second or two (the page refreshes every 5 s). "Celery worker" and "Celery beat" show when each last ran; beat runs every 30 s.

## Configuration

All settings come from the environment (or `.env`):

| Variable                       | Default                    |
| ------------------------------ | -------------------------- |
| `DJANGO_DEBUG`                 | `0`                        |
| `DJANGO_SECRET_KEY`            | required unless debug      |
| `DJANGO_ALLOWED_HOSTS`         | `localhost,127.0.0.1`      |
| `DJANGO_CSRF_TRUSTED_ORIGINS`  | empty                      |
| `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, `PGPASSWORD` | `127.0.0.1`, `5432`, `invoicer`, `invoicer`, empty |
| `CELERY_BROKER_URL`            | `redis://127.0.0.1:6379/0` |

Behind a proxy or tunnel, add its hostname to `DJANGO_ALLOWED_HOSTS` (a leading dot matches subdomains, e.g. `.example.dev`), and for HTTPS add the origin to `DJANGO_CSRF_TRUSTED_ORIGINS` (e.g. `https://*.example.dev`), or the Issue button fails with a CSRF error.

## Tests

```sh
uv run pytest
```

Needs Postgres; Celery runs tasks eagerly in tests, so Redis is not needed.
