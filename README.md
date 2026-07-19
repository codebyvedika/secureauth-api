# SecureAuth API

**Live API**: https://secureauth-api-production-ff18.up.railway.app/docs

A production-style Role-Based Access Control (RBAC) system built with FastAPI, featuring JWT authentication, refresh tokens, and full audit logging of user and admin actions.

## What This Solves

Most applications need the same foundation: users need to sign up, log in securely, and different users need different levels of access (regular user, manager, admin). This project implements that foundation in a clean, reusable way — the kind of system that sits at the core of almost every SaaS product, internal tool, or multi-tenant platform.

## Features

- JWT Authentication — access tokens (short-lived) + refresh tokens (long-lived)
- Role-Based Access Control — three roles (admin, manager, user), with route-level permission checks
- Password Security — bcrypt hashing, minimum password strength enforced
- Audit Logging — every login, registration, role change, and deletion is recorded
- Clean Architecture — separated into routes / schemas / models / CRUD / core layers
- Database Migrations — Alembic set up for version-controlled schema changes
- Tested — Pytest suite covering registration, login, token refresh, role permissions, and audit trail creation

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | FastAPI |
| Database | PostgreSQL + SQLAlchemy 2.0 |
| Migrations | Alembic |
| Auth | JWT (python-jose) + bcrypt (passlib) |
| Testing | Pytest + SQLite in-memory DB |

## Setup Instructions

    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env
    uvicorn app.main:app --reload

API live at http://localhost:8000, docs at http://localhost:8000/docs.

A Dockerfile is also included for containerized deployment.

## Running Tests

    pytest -v

## API Endpoints

| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | /api/v1/auth/register | Public | Create a new account |
| POST | /api/v1/auth/login | Public | Log in, receive tokens |
| POST | /api/v1/auth/refresh | Public | Get new access token |
| GET | /api/v1/users/me | Authenticated | Get own profile |
| PATCH | /api/v1/users/me | Authenticated | Update own profile |
| GET | /api/v1/users | Admin/Manager | List all users |
| PATCH | /api/v1/admin/users/{id}/role | Admin | Change a user's role |
| GET | /api/v1/admin/audit-logs | Admin | View audit trail |

Full interactive docs at /docs.

## Design Notes

- Refresh tokens are used so access tokens can be kept short-lived (30 minutes) without forcing users to log in repeatedly.
- Audit logging is separated from business logic — it happens via explicit calls in the route layer, keeping the log trail intentional and readable.
- The UUID type is database-portable (app/db/types.py) so the same models work against PostgreSQL in production and SQLite in-memory for fast test runs.
- Role checks happen via dependency injection (require_roles), keeping permission logic declarative and out of the endpoint bodies.

## Possible Extensions

- Email verification on signup
- Password reset flow
- Rate limiting on login attempts
- OAuth2 social login (Google/GitHub)
- Multi-tenancy (organization-scoped users)