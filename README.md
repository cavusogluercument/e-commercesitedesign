# E&C | Culture, Art & Technology

A Turkish-language, multi-department e-commerce portfolio project by **Ercüment Çavuşoğlu**.

[![Storefront checks](https://github.com/cavusogluercument/e-commercesitedesign/actions/workflows/ci.yml/badge.svg)](https://github.com/cavusogluercument/e-commercesitedesign/actions/workflows/ci.yml)
[![Browser tests](https://github.com/cavusogluercument/e-commercesitedesign/actions/workflows/browser.yml/badge.svg)](https://github.com/cavusogluercument/e-commercesitedesign/actions/workflows/browser.yml)
[![Backend checks](https://github.com/cavusogluercument/e-commercesitedesign/actions/workflows/backend.yml/badge.svg)](https://github.com/cavusogluercument/e-commercesitedesign/actions/workflows/backend.yml)

**[Live static demo](https://cavusogluercument.github.io/e-commercesitedesign/)** · **[Browser screenshot artifacts](https://github.com/cavusogluercument/e-commercesitedesign/actions/runs/50508544236)**

## Features
- Responsive retail storefront, campaign carousel, category navigation, search, filters, discounts and progressive catalog rendering.
- 100 catalog entries: 12 books and 22 each in stationery, music, games and technology.
- Product detail pages, browser-persistent favorites and cart.
- Django session authentication, profile and delivery address APIs.
- Demo checkout with server-calculated prices, transactional stock updates and order history API.
- Django administration for products, inventory and orders.

## Architecture
```mermaid
flowchart TD
 A[HTML CSS JavaScript] --> B[Django API]
 B --> C[(SQLite or PostgreSQL)]
 B --> D[Django Admin]
 A --> E[Static JSON fallback]
```

## Quick start: static demo
```bash
git clone https://github.com/cavusogluercument/e-commercesitedesign.git
cd e-commercesitedesign
python -m http.server 8000
```
Open http://localhost:8000. Static mode does not create server-side accounts or orders.

## Full-stack local development
```bash
python -m pip install -r backend/requirements.txt
python backend/manage.py makemigrations store
python backend/manage.py migrate
python backend/manage.py import_catalog
python backend/manage.py createsuperuser
python backend/manage.py runserver
```
Use http://localhost:8000/ for the store, /account/ for accounts and /admin/ for administration.

## Docker development
Copy .env.example to .env and replace both example values with unique local secrets. Do not commit .env.
```bash
docker compose up --build -d
docker compose exec web python backend/manage.py import_catalog
docker compose exec web python backend/manage.py createsuperuser
```
The Compose stack uses PostgreSQL 16 and a persistent database volume. Docker execution is not yet verified. Catalog import is intended for demo initialization; reimporting can overwrite stock.

## API
| Method | Path | Purpose |
|---|---|---|
| GET | /api/health/ | Health |
| GET | /api/products/ | Catalog |
| GET | /api/account/ | Session and CSRF cookie |
| POST | /api/account/register/ | Register |
| POST | /api/account/login/ | Login |
| POST | /api/account/logout/ | Logout |
| GET, PATCH | /api/profile/ | Profile |
| GET, POST | /api/addresses/ | Addresses |
| PATCH, DELETE | /api/addresses/{id}/ | Address management |
| GET, POST | /api/orders/ | Order history and demo checkout |

Authenticated mutations require session cookies and CSRF protection.

## Tests and screenshots
```bash
python backend/manage.py test store
npm install --no-save playwright
npx playwright install chromium
node tests/browser.cjs
```
Run the browser suite with a static HTTP server on port 8000. It captures desktop, mobile and cart screenshots in screenshots/. See the linked Actions run for real screenshots.

## Full-stack browser test
The CI browser workflow also starts Django and runs `node tests/checkout.cjs` to exercise registration, product selection, delivery address, demo order and account history. The full-stack browser suite passed in [this CI run](https://github.com/cavusogluercument/e-commercesitedesign/actions/runs/50508544236).

## Limitations
Educational demonstration only. No real payments, shipping or production deployment. Non-book products are fictional and use shared category illustrations. Profile editing UI remains incomplete; account page includes order history. Docker execution still requires verification. Migrations are generated during local setup.

## Author
[Ercüment Çavuşoğlu](https://github.com/cavusogluercument)


## Payment integration status

The storefront is a demo, not a production payment service. The backend contains an experimental iyzico sandbox adapter, payment records, ownership checks, token hashing, provider-result verification, and a disabled-by-default callback. No customer-facing provider checkout is enabled. Existing orders remain demo orders. Never supply live payment credentials. Provider checkout initialization, reservation expiry and stock recovery, refunds, committed migrations, and end-to-end sandbox verification are release blockers for payment activation. See [ROADMAP.md](ROADMAP.md) for future work.
