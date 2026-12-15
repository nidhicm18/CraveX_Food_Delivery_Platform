# CraveX – Food Delivery & Restaurant Management (Django + SQLite)

A working Django MVT food-delivery platform: customers, restaurant owners, kitchen staff, delivery partners and administrators, each with role-protected dashboards.

## Implemented in this version
- Custom user model with roles (customer / owner / kitchen / delivery / admin); registration, login, logout
- Restaurants with admin approval and audit log; owner CRUD for categories and dishes, availability toggle
- Discovery: home page, restaurant list with search (name/cuisine/area/dish), veg filter, pagination
- Session cart, quantity update/remove, coupons (expiry, minimum order, cap), server-side totals (tax, delivery fee, discount)
- Atomic checkout, unique order numbers, price snapshots, COD or online payment record
- Order lifecycle with enforced role-based transitions and timestamped events: Placed → Accepted → Preparing → Ready → Picked Up → Out for Delivery → Delivered; customer cancellation; rejection
- Kitchen queue, delivery partner dashboard (claim & update), admin dashboard (stats, approvals), Django admin for everything else
- 11 automated tests (totals, coupons, snapshots, transitions, permissions, approvals, menu security)

## Not yet implemented (planned)
Image uploads, add-ons, reviews/ratings, favourites, refunds UI, loyalty/referrals, scheduling, support tickets, notifications, invoices, analytics charts, Leaflet maps, GSAP/Three.js animation, AI recommendations, staff management, delivery verification workflow, payment gateway adapter. Models/services are structured so these can be added as new apps.

## Payments
Online payments are **never** marked paid automatically. Without `CRAVEX_GATEWAY_KEY` the payment stays `pending` for manual confirmation (edit in Django admin). No gateway adapter is included yet; card data is never stored.
Optional env vars: `CRAVEX_GATEWAY_KEY`, `CRAVEX_TAX_RATE` (default 0.05).

## Folder structure
```
myproject/
  manage.py  requirements.txt
  myproject/ (settings, urls)
  accounts/ (User model, auth)   restaurants/ (restaurants, menu, coupons, dashboards, seed_demo)
  orders/ (orders, payments, services.py business logic, tests.py)
  templates/  static/{css,js,img}
```

## Setup (Windows CMD)
```
cd myproject
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```
Open http://127.0.0.1:8000/ . Admin superuser of your own: `python manage.py createsuperuser`.

## Development logins (created by `seed_demo`, password `demo12345`)
customer1, owner1, kitchen1, rider1, admin1. Development only.
Coupon: `WELCOME10`.

## Tests
`python manage.py test`

## Troubleshooting
- Images missing: dishes/restaurants use image URLs (no upload yet); a stock fallback is used.
- Static not loading in production: run `python manage.py collectstatic`.
