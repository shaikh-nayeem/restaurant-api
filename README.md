# Nayeem's Kitchen: Restaurant Ordering API

![Tests](https://github.com/shaikh-nayeem/restaurant-api/actions/workflows/tests.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-009688)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-336791)

A REST API and website for a restaurant. Customers browse the menu and place orders; admins manage the menu and move orders through their status.

**Live demo:** https://restaurant-api-y34v.onrender.com · **API docs:** https://restaurant-api-y34v.onrender.com/docs

> Hosted on a free plan: the first visit after 15 minutes of no traffic can take about 50 seconds while the server wakes up.

## Screenshots

| Menu | Search and filter |
|---|---|
| <img src="screenshots/01-menu.png" width="420"> | <img src="screenshots/02-search-filter.png" width="420"> |

| Sign up | Cart |
|---|---|
| <img src="screenshots/03-signup.png" width="420"> | <img src="screenshots/04-cart.png" width="420"> |

| Order placed | Admin: orders |
|---|---|
| <img src="screenshots/05-order-placed.png" width="420"> | <img src="screenshots/06-admin-orders.png" width="420"> |

| Admin: order delivered | Admin: hide dishes |
|---|---|
| <img src="screenshots/07-status-delivered.png" width="420"> | <img src="screenshots/08-admin-hide-dishes.png" width="420"> |

| Hidden dishes leave the menu | CI: tests pass on every push |
|---|---|
| <img src="screenshots/09-menu-after-hide.png" width="420"> | <img src="screenshots/11-ci-passing.png" width="420"> |

<details>
<summary>Interactive API docs (Swagger)</summary>
<img src="screenshots/10-api-docs.jpg" width="600">
</details>

## Features

- **Accounts:** sign up and log in with JWT tokens; passwords hashed with Argon2
- **Roles:** customers and admins; admin-only routes return 403 to customers
- **Menu:** search by name, filter by category, paging; admins add, edit, hide or delete dishes
- **Orders:** the server calculates the total from database prices; each order keeps the price paid
- **Status flow:** pending → preparing → delivered, or pending → cancelled; anything else is rejected
- **Website:** menu, cart, my orders and an admin panel, served by the same API
- **Quality:** 30 automated tests, run by GitHub Actions on every push

## Tech stack

| Area | Tools |
|---|---|
| API | Python 3.11, FastAPI, Pydantic |
| Database | PostgreSQL 17, SQLAlchemy 2, Alembic migrations |
| Security | JWT (PyJWT), Argon2 (pwdlib) |
| Testing | pytest, a separate test database |
| DevOps | Docker, Docker Compose, GitHub Actions |
| Hosting | Render (API), Neon (PostgreSQL) |
| Frontend | HTML, CSS, JavaScript (no framework) |

## API

| Method | Path | Who | What it does |
|---|---|---|---|
| POST | `/auth/signup` | anyone | Create a customer account |
| POST | `/auth/login` | anyone | Get a JWT token |
| GET | `/auth/me` | logged in | Current user |
| GET | `/users` | admin | List users |
| GET | `/menu` | anyone | List dishes (`search`, `category`, `limit`, `offset`) |
| GET | `/menu/{id}` | anyone | One dish |
| POST | `/menu` | admin | Add a dish |
| PATCH | `/menu/{id}` | admin | Change some fields of a dish |
| DELETE | `/menu/{id}` | admin | Delete a dish (409 if it has been ordered) |
| POST | `/orders` | logged in | Place an order |
| GET | `/orders/me` | logged in | My orders, newest first |
| GET | `/orders/{id}` | owner or admin | One order |
| GET | `/orders` | admin | All orders (`status` filter) |
| PATCH | `/orders/{id}/status` | admin | Move an order to its next status |
| GET | `/health` | anyone | API and database check |

## Design decisions

- **Prices come from the database, never the customer.** The order request has only dish ids and quantities, so nobody can change what they pay.
- **Each order item stores `unit_price`.** If a price changes later, old orders still show what was paid.
- **One transaction per order.** The order and its items are saved together, or not at all.
- **404 for other people's orders.** A 403 would reveal that the order exists.
- **The same error for a wrong email or a wrong password,** so the login can't be used to find out who has an account.
- **Admins can't be created through signup.** Roles are changed by a server-side script only.
- **Rules are also in the database.** Check constraints limit roles, statuses and quantities, even if a bug skips the API checks.
- **Ordered dishes are hidden, not deleted,** so order history stays complete.

## Run it locally

Needs [Docker Desktop](https://www.docker.com/products/docker-desktop/).

```bash
cp .env.example .env          # then put a long random value in JWT_SECRET
docker compose up -d --build
docker compose exec api python -m app.seed
```

Open http://localhost:8001. To make an account an admin, sign up and then run:

```bash
docker compose exec api python -m app.make_admin you@example.com
```

## Run the tests

The tests use their own database, `restaurant_test`, so your data is never touched.

```bash
docker compose exec db createdb -U restaurant restaurant_test
python -m venv .venv && .venv\Scripts\activate    # Windows
pip install -r requirements.txt
pytest
```

## Project structure

```
app/
  main.py          app setup, home page, health check
  config.py        settings from environment variables
  database.py      database connection
  models.py        tables (users, menu_items, orders, order_items)
  schemas.py       request and response shapes
  security.py      password hashing and JWT tokens
  routers/         auth, users, menu, orders
  static/          the website
  seed.py          sample menu
  make_admin.py    give a user the admin role
alembic/           database migrations
tests/             pytest suite
```

## What I'd add next

- Online payment with Stripe (test mode) and webhooks
- Customers cancelling their own pending orders
- Rate limiting on login
- Refresh tokens
- Paging information (total count) in list responses
