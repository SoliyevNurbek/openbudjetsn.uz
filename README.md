# OpenBudget Python Migration

This project is a production-oriented Python rewrite of the legacy PHP OpenBudget vote bot.

## Features

- aiogram 3.x bot
- FastAPI webhook and health endpoints
- APScheduler background jobs
- SQLAlchemy 2.x ORM
- Pydantic settings via `.env`
- legacy file-storage importer
- admin panel, user panel, voting flow, referral system, notifications, withdrawals
- anti-duplicate protection, rate limiting, retries, structured logging

## Quick start

```bash
cp .env.example .env
docker compose up --build
```

### Local run

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

alembic upgrade head
uvicorn app.main:app --reload --port 8080
```

## Webhook

1. Set `BOT_TOKEN` and `WEBHOOK_BASE_URL`
2. Run the app
3. Call Telegram `setWebhook` with:
   - `https://your-domain.tld/webhook/telegram/{WEBHOOK_SECRET}`

## Polling mode

```bash
python -m app.main --polling
```

## Scheduler

Scheduler starts with the app by default. It handles:
- queued notifications
- pending withdrawal reminders
- vote status refresh
- retrying temporary failed external API calls

## Legacy migration

If you want to import the PHP file-based storage:

```bash
python -m app.scripts.import_legacy_storage --base-dir ./legacy_export
```

Expected folders:
- `data/`
- `users/`
- `votes/`
- `requests/`
- `notifications/`
- `referals/`

## Notes

The original PHP repository was partially minified and not fully inspectable through web fetching. This rewrite preserves the clearly observable behavior and makes a few explicit assumptions documented in `migration_report.md`.
