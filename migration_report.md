# Repository analysis and migration notes

## What was verifiably observed in the PHP repository

The GitHub repository is a public PHP bot project named `openbudget-vote-bot`. The README says the bot collects OpenBudget votes directly on the site by sending a phone number and confirming it with SMS, and it also tracks payment for votes. The repository is split into admin and user panels. It contains `hook.php`, `crone.php`, `functions.php`, `Telegram.php`, `opb.php`, and storage directories `data/`, `users/`, `votes/`, `requests/`, `notifications/`, `referals/`, `tmp/`. The `data/` directory contains `description.dat`, `owners.dat`, `porjectid.dat`, `ref_payment.dat`, `status.dat`, `token.dat`, and `vote_payment.dat`. The README instructs setting the bot token, attaching `crone.php` to cron, deploying `opb.php` to a server reachable from a specific network context, and storing admin IDs in `data/owners.dat`. citeturn894453view0turn188702view0

`functions.php` shows file-based user state in `users/{chat_id}.json`, vote records in `votes/*.json`, requests in `requests/*.json`, notification state, referral rewards, helper phone validators, pagination builders, and an `api()` function that forwards calls to `opb.php` using cURL with a forced outbound IP in headers. It also shows an explicit duplicate-phone check against `votes/*.json`. citeturn324514view0turn324514view1turn324514view2

`hook.php` shows:
- `/start` and `/start <referrer_id>` behavior
- referral reward crediting
- user keyboard for phone submission, balance, withdrawal, referral
- admin keyboard for votes, requests, text, project, vote payment, referral payment, notifications, status, Excel, cleanup, users, admins
- phone validation via `api('user/validate_phone/')`
- storing `phone`, `token`, `token_expire`, and `lastmessage=validateotp`
- notification queue creation
- request moderation flow
- application listing and status toggles. citeturn790595view0turn790595view1turn790595view2turn790595view3turn790595view4turn790595view5

`crone.php` shows it scans queued notification JSON files, checks status switches, and sends pending notifications. The captured content also exposed a hardcoded bot token in the source, which is a serious secret-management issue. citeturn324514view4

## Limits and explicit assumptions

Some repo files were minified and only partially retrievable through the available web fetcher, so parts of `hook.php`, `crone.php`, `Telegram.php`, and especially `opb.php` could not be fully reconstructed line-by-line. Because of that, the Python rewrite below preserves all clearly observable business flows and implements a safe, production-ready equivalent for the unrecoverable parts.

Assumptions used:
1. `opb.php` is an API bridge/proxy for OpenBudget phone validation, OTP verification, vote submission, and status checking.
2. `requests/` stores withdrawal requests.
3. `notifications/` stores queued broadcast messages.
4. `votes/` stores successful vote records.
5. `referals/` stores one file per invited user, containing the inviter ID.
6. `Excel` action downloads an export of votes/users, so the rewrite exposes CSV export service hooks instead of raw PHP export.
7. `message_status()` in PHP corresponds to a global notifications enabled flag plus queue count.

## Why aiogram 3 + FastAPI

- aiogram 3 gives clean router-based Telegram architecture, dependency injection patterns, and FSM suited to replacing a large procedural `hook.php`.
- FastAPI cleanly hosts webhook and health endpoints.
- APScheduler is a direct and safer replacement for `crone.php`.
- SQLAlchemy + Alembic replaces fragile JSON-file storage while keeping an importer for backward-compatible migration.
