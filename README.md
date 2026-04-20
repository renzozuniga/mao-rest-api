# MAO REST API

E-commerce REST API built with **FastAPI** + **PostgreSQL** (Supabase).

**Live demo:** `https://mao-rest-api.onrender.com/docs`

---

## Features

- JWT authentication (access token 30 min + refresh token 7 days)
- Role-based access control: **Admin** and **Customer**
- Full product catalogue: categories, products with pagination and filtering
- Order management with automatic stock deduction
- Automatic Swagger UI at `/docs` and ReDoc at `/redoc`
- 85%+ test coverage with pytest

## Tech stack

| Layer | Technology |
|---|---|
| Framework | FastAPI 0.111 |
| Database | PostgreSQL (Supabase free tier) |
| ORM | SQLAlchemy 2.0 |
| Validation | Pydantic v2 |
| Auth | python-jose (JWT) + passlib (bcrypt) |
| Testing | pytest + pytest-cov |
| Deploy | Render (free tier) |

## API endpoints

```
GET  /                              Health check (public)

POST /api/v1/auth/register          Register new user
POST /api/v1/auth/login             Login → access + refresh tokens
POST /api/v1/auth/refresh           Get new access token

GET  /api/v1/users/me               My profile (auth)
PATCH /api/v1/users/me              Update my profile (auth)
GET  /api/v1/users                  List all users (admin)
GET  /api/v1/users/{id}             Get user by ID (admin)
PATCH /api/v1/users/{id}/role       Change user role (admin)

GET  /api/v1/categories             List categories (public)
GET  /api/v1/categories/{id}        Get category (public)
POST /api/v1/categories             Create category (admin)
PATCH /api/v1/categories/{id}       Update category (admin)
DELETE /api/v1/categories/{id}      Delete category (admin)

GET  /api/v1/products               List products, filter + paginate (public)
GET  /api/v1/products/{id}          Get product (public)
POST /api/v1/products               Create product (admin)
PATCH /api/v1/products/{id}         Update product (admin)
DELETE /api/v1/products/{id}        Soft-delete product (admin)

POST /api/v1/orders                 Place order (auth)
GET  /api/v1/orders                 List orders: own (customer) / all (admin)
GET  /api/v1/orders/{id}            Get order (own or admin)
PATCH /api/v1/orders/{id}/status    Update order status (admin)
```

---

## Part 1 — Local development

### Prerequisites

- Python 3.12 — download from [python.org](https://www.python.org/downloads/)
- Git — download from [git-scm.com](https://git-scm.com)

Verify in Git Bash:

```bash
python --version   # should say 3.12.x
git --version
```

If you have multiple Python versions, use `py -3.12` instead of `python`.

---

### 1.1 Create the virtual environment

```bash
cd ~/Documents/Claude/Projects/MAO/rest-api

# Windows (Git Bash)
py -3.12 -m venv venv
source venv/Scripts/activate

# macOS / Linux
python3.12 -m venv venv
source venv/bin/activate
```

Your terminal prompt will show `(venv)` when active.

---

### 1.2 Install dependencies

```bash
pip install -r requirements.txt
```

All packages should install without errors on Python 3.12 (psycopg2-binary and pydantic-core both have pre-built wheels for 3.12).

---

### 1.3 Configure environment variables

```bash
cp .env.example .env
```

Open `.env` and set at minimum:

```env
# For local dev, SQLite is fine — no Supabase needed yet:
DATABASE_URL=sqlite:///./mao_api.db

# Generate a real secret key:
SECRET_KEY=<paste output of: python -c "import secrets; print(secrets.token_hex(32))">
```

---

### 1.4 Seed demo data

```bash
python seed.py
```

Output:
```
✅  Seed complete!
   Admin:    admin@mao.dev     / Admin1234!
   Customer: customer@mao.dev  / Customer1234!
```

---

### 1.5 Start the development server

```bash
uvicorn app.main:app --reload
```

Open your browser:

| URL | Description |
|---|---|
| http://localhost:8000 | Health check |
| http://localhost:8000/docs | **Swagger UI** (interactive) |
| http://localhost:8000/redoc | ReDoc documentation |

---

### 1.6 Test the API with Swagger

1. Go to **http://localhost:8000/docs**
2. Click `POST /api/v1/auth/login` → **Try it out**
3. Enter `{"email": "admin@mao.dev", "password": "Admin1234!"}`
4. Copy the `access_token` from the response
5. Click the **Authorize** button (🔒) at the top right
6. Paste the token and click **Authorize**
7. Now all protected endpoints are unlocked for testing

---

### 1.7 Run the test suite

```bash
pytest
```

Expected output:
```
tests/test_auth.py ............... 15 passed
tests/test_categories.py ......... 11 passed
tests/test_products.py ........... 13 passed
tests/test_orders.py ............. 13 passed

---------- coverage: app ----------
TOTAL    87%

52 passed in X.XXs
```

To see the full coverage report per file:

```bash
pytest --cov=app --cov-report=html
# Then open: htmlcov/index.html
```

---

## Part 2 — Push to GitHub

### 2.1 Create the repository

1. Go to [github.com/new](https://github.com/new)
2. Repository name: `mao-rest-api`
3. Visibility: **Public** (required for Render free tier)
4. **Do NOT** initialize with README (you already have one)
5. Click **Create repository**

### 2.2 Initialize and push

In Git Bash from the `rest-api/` folder:

```bash
git init
git add .
git commit -m "feat: initial REST API — FastAPI + JWT + PostgreSQL"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/mao-rest-api.git
git push -u origin main
```

> If asked for credentials with 2FA: use your **Personal Access Token** (not your password).
> Generate one at Settings → Developer settings → Personal access tokens → Fine-grained tokens.
> Scopes needed: **Contents** (read/write).

Verify the push succeeded at `https://github.com/YOUR_USERNAME/mao-rest-api`.

---

## Part 3 — Supabase PostgreSQL (free database)

### 3.1 Create a Supabase project

1. Go to [supabase.com](https://supabase.com) and sign up (free)
2. Click **New project**
3. Fill in:
   - **Organization:** your personal org
   - **Name:** `mao-rest-api`
   - **Database password:** choose a strong password and **save it**
   - **Region:** South America (São Paulo) — closest to Peru
4. Click **Create new project** — takes ~2 minutes

### 3.2 Get the connection string

1. In your Supabase dashboard, click **Project Settings** (gear icon, left sidebar)
2. Go to **Database** → **Connection string** tab
3. Select **URI** format
4. Copy the string — it looks like:

```
postgresql://postgres:[YOUR-PASSWORD]@db.xxxxxxxxxxxx.supabase.co:5432/postgres
```

5. Replace `[YOUR-PASSWORD]` with the database password you chose

> Keep this URL secret — never commit it to GitHub.

### 3.3 Test the connection locally (optional)

Update your `.env`:

```env
DATABASE_URL=postgresql://postgres:[YOUR-PASSWORD]@db.xxxxxxxxxxxx.supabase.co:5432/postgres
```

Then run `uvicorn app.main:app --reload` — FastAPI will create the tables automatically on startup via `Base.metadata.create_all()`.

Run `python seed.py` to populate Supabase with demo data.

---

## Part 4 — Deploy to Render ($0)

### 4.1 Create the Render service

1. Go to [render.com](https://render.com) and sign up with your GitHub account
2. Click **New** → **Web Service**
3. Connect your `mao-rest-api` repository
4. Configure the service:

| Field | Value |
|---|---|
| Name | `mao-rest-api` |
| Region | Oregon (US West) |
| Branch | `main` |
| Runtime | **Python** |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Instance Type | **Free** |

### 4.2 Set environment variables in Render

In the **Environment** section, add these variables:

| Key | Value |
|---|---|
| `DATABASE_URL` | Your Supabase connection string (from Step 3.2) |
| `SECRET_KEY` | `python -c "import secrets; print(secrets.token_hex(32))"` (run locally, paste result) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` |

> `render.yaml` already includes `SECRET_KEY: generateValue: true` so Render will auto-generate it if you skip it. The `DATABASE_URL` must be set manually.

### 4.3 Deploy

1. Click **Create Web Service**
2. Render will clone your repo and run `pip install -r requirements.txt`
3. The `.python-version` file ensures Python 3.12.9 is used

**First deploy takes 3–5 minutes.** Watch the logs for:

```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:XXXXX
```

### 4.4 Seed the production database

Once deployed, run the seed script pointing to your Supabase URL:

```bash
# Locally, with the production DATABASE_URL in your .env
DATABASE_URL=postgresql://postgres:...@db.xxx.supabase.co:5432/postgres python seed.py
```

### 4.5 Verify your deployment

Your API is live at `https://mao-rest-api.onrender.com` (or similar URL shown by Render).

Test the health check:

```bash
curl https://mao-rest-api.onrender.com/
# {"status":"ok","version":"1.0.0","docs":"/docs"}
```

Open the Swagger UI:

```
https://mao-rest-api.onrender.com/docs
```

> **Cold start note:** Render's free tier spins down after 15 minutes of inactivity. The first request after sleep takes ~30 seconds. This is normal for free tier.

---

## Part 5 — Ongoing workflow

### Push changes

```bash
git add .
git commit -m "feat: add new endpoint"
git push
```

Render detects the push and redeploys automatically.

### Run tests before every push

```bash
pytest
```

Never push with failing tests.

### Update landing page link

Once deployed, update the Analytics Dashboard card URL in the landing page (`Portfolio.jsx`) to point to `https://mao-rest-api.onrender.com/docs`.

---

## Project structure

```
rest-api/
├── app/
│   ├── main.py              # FastAPI app, CORS, router includes
│   ├── config.py            # Pydantic settings (reads .env)
│   ├── database.py          # SQLAlchemy engine + session + Base
│   ├── core/
│   │   ├── security.py      # JWT creation/decoding, bcrypt hashing
│   │   └── dependencies.py  # get_current_user, require_admin
│   ├── models/
│   │   ├── user.py          # User, UserRole enum
│   │   ├── category.py      # Category
│   │   ├── product.py       # Product (soft-delete via is_active)
│   │   └── order.py         # Order, OrderItem, OrderStatus enum
│   ├── schemas/
│   │   ├── auth.py          # Login/token request+response shapes
│   │   ├── user.py          # UserCreate, UserOut, UserRoleUpdate
│   │   ├── category.py      # CategoryCreate/Update/Out
│   │   ├── product.py       # ProductCreate/Update/Out
│   │   └── order.py         # OrderCreate, OrderOut, OrderStatusUpdate
│   └── routers/
│       ├── auth.py          # /auth/register, /login, /refresh
│       ├── users.py         # /users/me, /users (admin)
│       ├── categories.py    # /categories CRUD
│       ├── products.py      # /products CRUD + filter/pagination
│       └── orders.py        # /orders CRUD + status management
├── tests/
│   ├── conftest.py          # In-memory SQLite, shared fixtures
│   ├── test_auth.py         # 15 tests
│   ├── test_categories.py   # 11 tests
│   ├── test_products.py     # 13 tests
│   └── test_orders.py       # 13 tests
├── seed.py                  # Demo data (admin + customer + 8 products)
├── requirements.txt
├── pytest.ini
├── render.yaml
├── .python-version          # 3.12.9 — prevents Render using Python 3.14
└── .env.example
```

---

## Cost summary

| Service | Plan | Cost |
|---|---|---|
| Render (API server) | Free tier | $0/month |
| Supabase (PostgreSQL) | Free tier (500 MB) | $0/month |
| GitHub (repo) | Free public repo | $0/month |
| **Total** | | **$0/month** |
