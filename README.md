# Smart E-Commerce Platform — Product Catalog, Cart & Stripe Checkout

FastAPI backend + plain HTML/CSS/JS frontend, backed by **MySQL**.

```
smart-ecommerce-mysql/
├── fastapi_backend/    # Product/Cart/Checkout/Payment APIs (Python/FastAPI + MySQL)
├── frontend/            # HTML/CSS/JS storefront (incl. Database Viewer, Orders)
└── postman/             # Postman collection
```

---

## What's inside

**Product APIs**
- `GET /products/` — filters: `category`, `min_price`, `max_price`, `in_stock`, `sort_by` (`price`/`popularity`/`name`), `order`
- `GET /products/category/{category}` — same filters, scoped to one category
- `GET /products/{id}`

**Cart APIs** — every response includes automatic calculations
- `POST /cart/add`
- `PUT /cart/update`
- `DELETE /cart/remove`
- `GET /cart`

**Checkout & Payments (new)**
- `POST /checkout/` — validates the cart, calculates the total, creates an
  `Order` (+ `OrderItem` line-item snapshots) and a `Payment` record, then
  creates a **Stripe Checkout Session** (which also creates the underlying
  Stripe **PaymentIntent**). Returns a `checkout_url` — redirect the browser
  there to pay.
- `POST /webhooks/stripe` — Stripe calls this after payment succeeds/fails.
  Flips `Order.payment_status` / `Order.order_status`, updates the `Payment`
  row, and decrements product stock once payment is confirmed.
- `GET /orders/` — the logged-in user's own orders (with items + payments)
- `GET /orders/{id}` — a single order (owner, or admin/staff)
- `GET /orders/all` — every order (admin/staff only)
- `PUT /orders/{id}/status` — move an order along `pending → paid → shipped →
  delivered` or `cancelled` (admin/staff only)

Each cart/checkout response includes:
```json
{
  "items": [ { "product_name": "...", "unit_price": 19.99, "quantity": 2, "item_total": 39.98 } ],
  "cart_total": 39.98,
  "tax_rate": 0.08,
  "tax": 3.20,
  "grand_total": 43.18
}
```

**Order** — `user`, `items` (products), `total_amount`, `payment_status`
(`pending`/`paid`/`failed`/`refunded`), `order_status`
(`pending`/`paid`/`shipped`/`delivered`/`cancelled`), `created_at`.

**Payment** — `order_id`, `amount`, `payment_method`, `transaction_id`
(Stripe PaymentIntent id), `status`, `timestamp`.

**Relationships** — `User → Cart → Product`, `User → Order → OrderItem →
Product`, `Order → Payment`, all via foreign keys. Every query filters by the
logged-in user's id, so each user only ever sees their own cart/orders.

**Auth** — register, login, refresh, me, JWT, bcrypt hashing, Auth0 social
login, RBAC (admin / staff / customer).

**Database Viewer** (`frontend/database.html`) — an admin-only page showing
live Users / Products / Cart tables.

---

## MySQL Setup (do this first)

### 1. Create the database in MySQL Workbench

1. Open MySQL Workbench, connect to your local MySQL server
2. Open a new SQL tab and run:
   ```sql
   CREATE DATABASE ecommerce_db;
   ```
3. That's it — no tables to create manually. SQLAlchemy will create all
   tables automatically (including the new `orders`, `order_items`, and
   `payments` tables) the first time the FastAPI app starts.

### 2. Confirm your MySQL credentials

You'll need: host (usually `localhost`), port (usually `3306`), username
(often `root`), and your MySQL password.

---

## Backend Setup

```bash
cd fastapi_backend

python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux

pip install -r requirements.txt

copy .env.example .env         # Windows
# cp .env.example .env         # macOS/Linux
```

Open `.env` and edit:
```
DATABASE_URL=mysql+pymysql://root:your_mysql_password@localhost:3306/ecommerce_db
```

### Set up Stripe (new)

1. Create a free account at https://dashboard.stripe.com/register
2. Go to **Developers → API keys** and copy your **test** Secret key and
   Publishable key into `.env`:
   ```
   STRIPE_SECRET_KEY=sk_test_...
   STRIPE_PUBLISHABLE_KEY=pk_test_...
   ```
3. Install the [Stripe CLI](https://docs.stripe.com/stripe-cli) and run,
   in a separate terminal, while your backend is running:
   ```bash
   stripe login
   stripe listen --forward-to localhost:8000/webhooks/stripe
   ```
   This prints a `whsec_...` value — paste it into `.env` as
   `STRIPE_WEBHOOK_SECRET`. Keep this terminal running any time you test
   checkout locally; it's what forwards Stripe's payment-confirmation
   events to your backend.

Then create the tables and load sample data:
```bash
python seed_admin.py
python seed_products.py
uvicorn app.main:app --reload --port 8000
```

Confirm by going back to MySQL Workbench and running:
```sql
USE ecommerce_db;
SHOW TABLES;   -- now includes orders, order_items, payments
```

Swagger docs: **http://127.0.0.1:8000/docs**

---

## Frontend Setup

```bash
cd frontend
python -m http.server 5500
```

Open **http://127.0.0.1:5500/index.html**

---

## Try Checkout end-to-end

1. Register/login as a customer, add a few products to your cart
2. Open `cart.html` and click **Checkout with Stripe**
3. You're redirected to Stripe's hosted checkout page — pay with the test
   card `4242 4242 4242 4242`, any future expiry date, any CVC, any ZIP
4. Stripe redirects you back to `order-success.html`, and (via the webhook,
   forwarded by `stripe listen`) your order's `payment_status` flips to
   `paid` and product stock is decremented
5. Check `orders.html` for your order history, or MySQL Workbench:
   `SELECT * FROM orders; SELECT * FROM payments;`

If `payment_status` stays `pending` after paying, make sure the
`stripe listen --forward-to localhost:8000/webhooks/stripe` terminal is
still running — that's what delivers Stripe's confirmation to your backend.

---

## Postman

Import `postman/ecommerce_auth.postman_collection.json` — organized into
**Auth**, **Products**, **Cart**, **Checkout**, **Orders** folders, covering
every endpoint above.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'stripe'` | Run `pip install -r requirements.txt` again — it's in there now |
| `Stripe error: ...` on `POST /checkout/` | Double-check `STRIPE_SECRET_KEY` in `.env` is a valid **test** key (starts `sk_test_`) |
| Order stays `payment_status: pending` after paying | The `stripe listen --forward-to localhost:8000/webhooks/stripe` terminal isn't running, or `STRIPE_WEBHOOK_SECRET` in `.env` doesn't match the one it printed |
| `Invalid webhook signature` in backend logs | `STRIPE_WEBHOOK_SECRET` doesn't match the current `stripe listen` session — restart `stripe listen` and copy the new `whsec_...` value |
| `Access denied for user 'root'@'localhost'` | Your password in `.env` is wrong — double-check it matches MySQL Workbench's connection |
| `Unknown database 'ecommerce_db'` | You skipped the `CREATE DATABASE ecommerce_db;` step in MySQL Workbench |
| `Can't connect to MySQL server` | MySQL server isn't running — start it (Workbench usually shows server status, or check Windows Services for "MySQL80" or similar) |
| Tables don't appear in Workbench | Make sure you ran `python seed_admin.py` at least once — that's what triggers table creation |
