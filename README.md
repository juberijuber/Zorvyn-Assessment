# FinanceHub — Finance Data Processing & Access Control


A full-stack finance dashboard system with role-based access control, built with **FastAPI + PostgreSQL + React**.



---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | FastAPI (Python 3.11+) |
| Database | PostgreSQL (raw SQL via psycopg2) |
| Frontend | React + Vite (JavaScript) |
| Auth | JWT (python-jose + bcrypt) |
| Validation | Pydantic v2 (FastAPI built-in) |
| Charts | Recharts |
| API Docs | Swagger UI (auto-generated at `/docs`) |

---

## Project Structure

```
Zorvyn-Assessment/
├── backend/
│   ├── app/
│   │   ├── main.py             # FastAPI app, CORS, router registration
│   │   ├── config.py           # ENV-based configuration
│   │   ├── database.py         # psycopg2 connection pool + query helpers
│   │   ├── dependencies.py     # get_current_user, require_role() guards
│   │   ├── models/
│   │   │   ├── user.py         # User Pydantic schemas
│   │   │   └── record.py       # Financial Record Pydantic schemas
│   │   ├── routers/
│   │   │   ├── auth.py         # POST /auth/login, /auth/register, GET /auth/me
│   │   │   ├── users.py        # Admin user management routes
│   │   │   ├── records.py      # Financial records CRUD + filters
│   │   │   └── dashboard.py    # Analytics/summary endpoints
│   │   └── services/
│   │       ├── auth_service.py     # JWT creation/verification, password hashing
│   │       ├── user_service.py     # User DB queries
│   │       ├── record_service.py   # Record DB queries + filter logic
│   │       └── dashboard_service.py # Aggregation queries
│   ├── sql/
│   │   └── schema.sql          # PostgreSQL table definitions
│   ├── seed.py                 # Demo data seeder
│   ├── requirements.txt
│   └── .env                    # Environment variables (edit this)
│
├── frontend/
│   ├── src/
│   │   ├── api/client.js       # Axios client with JWT interceptor
│   │   ├── context/
│   │   │   └── AuthContext.jsx # JWT state, login/logout/hasRole
│   │   ├── components/
│   │   │   ├── Navbar.jsx      # Role-aware navigation bar
│   │   │   └── ProtectedRoute.jsx  # Auth + role route guards
│   │   └── pages/
│   │       ├── LoginPage.jsx   # Login form with demo quick-fill
│   │       ├── DashboardPage.jsx  # Analytics + charts (Analyst/Admin)
│   │       ├── RecordsPage.jsx # Records CRUD with filters + pagination
│   │       └── UsersPage.jsx   # User management (Admin only)
│   └── package.json
└── README.md
```

---

## Setup & Running

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL (running locally)

---

### 1. Database

Create a PostgreSQL database:

```sql
CREATE DATABASE finance_db;
```

---

### 2. Backend Setup

```bash
cd backend

# Copy and edit environment variables
# Update DATABASE_URL with your PostgreSQL credentials
# Example: postgresql://postgres:yourpassword@localhost:5432/finance_db
```

Edit `.env`:
```env
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/finance_db
SECRET_KEY=your-secret-key-here
```

Install dependencies and run:

```bash
pip install -r requirements.txt

# Tables are created automatically on startup.
# Then seed demo data:
python seed.py

# Start the backend:
uvicorn app.main:app --reload
```

Backend runs at: **http://localhost:8000**  
API Docs (Swagger): **http://localhost:8000/docs**

---

### 3. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at: **http://localhost:5173**

---

## Demo Accounts (after seeding)

| Role | Email | Password | Access |
|---|---|---|---|
| **Admin** | `admin@finance.dev` | `admin123` | Full access — all endpoints |
| **Analyst** | `analyst@finance.dev` | `analyst123` | Dashboard + create/update records |
| **Viewer** | `viewer@finance.dev` | `viewer123` | View records only |

---

## API Endpoints

### Auth — `/api/auth`
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/register` | Public | Register new user |
| POST | `/login` | Public | Login, returns JWT |
| GET | `/me` | Any | Current user profile |

### Users — `/api/users`  *(Admin only)*
| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | List all users (paginated) |
| GET | `/{id}` | Get user by ID |
| POST | `/` | Create user (any role) |
| PUT | `/{id}` | Update name/email/role/status |
| PATCH | `/{id}/status` | Toggle active/inactive |

### Financial Records — `/api/records`
| Method | Endpoint | Auth | Description |
|---|---|---|---|
| GET | `/` | All | List records with filters + pagination |
| GET | `/{id}` | All | Get record by ID |
| POST | `/` | Analyst, Admin | Create record |
| PUT | `/{id}` | Analyst, Admin | Update record |
| DELETE | `/{id}` | Admin | Soft delete record |

**Filter query params:** `?type=income&category=Salary&date_from=2024-01-01&date_to=2024-12-31&page=1&limit=20`

### Dashboard — `/api/dashboard`  *(Analyst & Admin)*
| Method | Endpoint | Description |
|---|---|---|
| GET | `/summary` | Total income, expenses, net balance |
| GET | `/by-category` | Totals grouped by category and type |
| GET | `/trends` | Monthly income vs expense (filterable by year) |
| GET | `/recent` | Most recent N records with creator name |

---

## Role & Permission Matrix

| Feature | Viewer | Analyst | Admin |
|---|:---:|:---:|:---:|
| Login, view own profile | ✅ | ✅ | ✅ |
| View financial records | ✅ | ✅ | ✅ |
| Filter records | ✅ | ✅ | ✅ |
| Access dashboard & analytics | ❌ | ✅ | ✅ |
| Create financial records | ❌ | ✅ | ✅ |
| Update financial records | ❌ | ✅ | ✅ |
| Soft-delete records | ❌ | ❌ | ✅ |
| Manage users | ❌ | ❌ | ✅ |

---

## Key Design Decisions

### 1. Raw SQL via psycopg2
All database queries are written in plain SQL using psycopg2 — no ORM. This gives full control over query behavior and makes the data layer explicit and auditable.

### 2. FastAPI Dependency Injection for RBAC
Role-based access control is implemented using FastAPI's `Depends()` system. `get_current_user` verifies JWT and loads the user; `require_role("analyst", "admin")` is a factory that returns a dependency checking the role. These compose cleanly at the route level.

### 3. Soft Deletes
Financial records are never hard-deleted. The `is_deleted` column preserves audit trails and data integrity. All read queries filter `WHERE is_deleted = FALSE`.

### 4. Controller/Service Split
Routers (controllers) handle HTTP concerns only — parsing input, calling services, returning responses. Services contain all business logic and SQL. This keeps things testable and separated.

### 5. Connection Pooling
`ThreadedConnectionPool` is used for PostgreSQL connections (1–10 connections). The `get_db()` context manager checks out and returns connections automatically, preventing leaks.

### 6. Pydantic Schemas — Separate Input/Output
Each model has distinct `Create`, `Update`, and `Response` schemas. This prevents mass assignment vulnerabilities and makes the API contract explicit.

### 7. Seed Script
`seed.py` creates demo users for each role and generates 30 realistic financial records spread across 12 months, enabling immediate API testing.

---

## Assumptions Made

- A user registers with `viewer` role by default; admins can elevate roles.
- Amount must always be > 0; financial type (income/expense) captures direction.
- Soft delete is used for records — hard delete is not supported.
- PostgreSQL is running locally; a cloud database can be used by changing `DATABASE_URL`.
- CORS is configured for `http://localhost:5173` (Vite dev server); update for production.

---

## Optional Enhancements Included

- ✅ **JWT Authentication** — stateless, time-limited tokens
- ✅ **Pagination** — page + limit on all list endpoints
- ✅ **Filtering** — type, category, date range on records
- ✅ **Soft Deletes** — records preserved with `is_deleted` flag
- ✅ **Swagger Docs** — auto-generated at `/docs`
- ✅ **Seeded Demo Data** — all three roles + 30 sample records
- ✅ **React Frontend** — dashboard charts, records CRUD, user management