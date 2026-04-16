# Portfolio Flask API

A small but solid Flask API project built to explore a more traditional Python backend stack.

This repo is centered on an expense tracker API with:

- JWT authentication
- per-user expense data
- filters by category and date
- monthly summary endpoints
- automated tests
- GitHub Actions

## Stack

- Python 3.12
- Flask
- SQLAlchemy
- Flask-JWT-Extended
- SQLite by default
- Pytest

## Quick start

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
copy .env.example .env
python run.py
```

## Main routes

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `GET /api/expenses`
- `POST /api/expenses`
- `PATCH /api/expenses/<expense_id>`
- `DELETE /api/expenses/<expense_id>`
- `GET /api/expenses/summary`
