# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Activate virtual environment
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run development server
python manage.py runserver

# Run all tests
python manage.py test

# Run tests for a specific app
python manage.py test users
python manage.py test ledger

# After model changes
python manage.py makemigrations
python manage.py migrate
```

## Architecture

Django REST Framework project with two apps: `users` and `ledger`.

**URL layout** — both apps are mounted under `/api/` in `ledger_project/urls.py`:

| Method | URL | Description |
|--------|-----|-------------|
| POST | `/api/auth/signup` | Register a new user |
| POST | `/api/auth/login` | Login, returns JWT token |
| GET/POST | `/api/accounts/` | List or create accounts (auth required) |
| GET/DELETE | `/api/accounts/<uuid>/` | Account detail (auth required) |
| GET/POST | `/api/accounts/<uuid>/transactions/` | List or create transactions (auth required) |
| CRUD | `/api/users/` | DRF ModelViewSet for users |

**Authentication** — custom JWT flow using `pyjwt` (not DRF's built-in token auth):
- `users/utils.py`: `generate_token(user_id)` / `decode_token(token)` / `hash_password` / `verify_password` (bcrypt)
- `users/authentication.py`: `JWTAuthentication(BaseAuthentication)` — reads `Authorization: Bearer <token>` header, returns the custom `User` instance
- `users/models.py`: Custom `User` model has `is_authenticated = True` property so DRF's `IsAuthenticated` permission works
- All `ledger` views declare `authentication_classes = [JWTAuthentication]` explicitly

**Ledger models** (`ledger/models.py`):
- `Account` — belongs to a `User` via FK; has `balance` (Decimal), `account_type` (savings/checking/credit), `currency`
- `Transaction` — belongs to an `Account` via FK; `transaction_type` (credit/debit), `amount`, `description`, `balance_after` (snapshot at time of transaction)

**Atomic balance update** — `TransactionListCreateView.post` uses `select_for_update()` inside `db_transaction.atomic()` to prevent race conditions when multiple concurrent debits/credits hit the same account. Input is validated before acquiring the lock.

**Database** — PostgreSQL (`ledger_app` database, `localhost:5432`). Settings use local peer/trust auth (no password). The `db.sqlite3` file in the repo root is unused.

**Settings notes** — `CORS_ALLOW_ALL_ORIGINS = True` (development only). The `DEFAULT_AUTHENTICATION_CLASSES` in `REST_FRAMEWORK` points to `users.authentication.JWTAuthentication`.

**Two serializers in `users`**:
- `UserSerializer` — read-only, excludes `password`
- `SignUpSerializer` — write-only signup, hashes password via `hash_password()` in `create()`
