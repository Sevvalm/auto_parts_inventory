# Automotive Spare Parts Inventory Tracking and Analysis System

Term project for **SWE307 – Software Systems Analysis and Design**.

A web-based inventory tracking, supplier order management, low-stock alerting, and ABC analysis system designed for small automotive repair shops and spare parts businesses.

---

## Key Features

- **Parts & Vehicle Compatibility Management:** Manage spare parts (`part_code`, `oem_code`, stock thresholds, purchase/sale prices, shelf location, default supplier) and search by code, name, OEM code, or compatible vehicle brand/model.
- **Stock Movements & Audit Trail:** Track stock inflows (`IN`), workshop usage (`SERVICE_USE`), counter sales (`SALE`), returns (`RETURN`), and count adjustments (`COUNT_ADJ`). Prevents negative stock and supports CSV export.
- **Supplier & Purchase Order Lifecycle:** Manage suppliers (with lead times) and handle orders across `DRAFT` → `PLACED` (Admin approval) → `PARTIALLY_DELIVERED` / `DELIVERED` or `CANCELLED`. Receiving deliveries automatically updates part stock and logs `IN` movements.
- **Low-Stock Alerts & Quick Reorder:** Evaluates `current_stock <= reorder_point`, open orders, and part criticality (`ABCClass.A`) to classify alerts as `URGENT_ORDER`, `NORMAL_ORDER`, or `ORDER_PENDING`, with one-click draft order creation from the dashboard.
- **ABC Analysis & Dead Stock Detection:** Classifies parts into Class A, B, or C using **Value-Based** or **Frequency-Based** Pareto strategies, computes stock turnover rates, and detects slow-moving/dead stock tying up capital.
- **Role-Based Authentication:** JWT bearer authentication (`bcrypt` password hashing) with soft-delete support across all database entities.

---

## User Roles & Permissions

| Module / Action | Admin | Warehouse Manager | Service Advisor |
| :--- | :---: | :---: | :---: |
| **Dashboard & Low-Stock Alerts** | ✅ | ✅ | ❌ |
| **Search & View Parts** | ✅ | ✅ | ✅ |
| **Create / Edit Parts & Compatibilities** | ✅ | ✅ | ❌ |
| **Delete Parts** | ✅ | ❌ | ❌ |
| **Movements (`SERVICE_USE`, `SALE`, `RETURN`)** | ✅ | ✅ | ✅ |
| **Movements (`IN`, `COUNT_ADJ`)** | ✅ | ✅ | ❌ |
| **Manage Suppliers (Create / Edit)** | ✅ | ✅ | ❌ |
| **Delete Suppliers** | ✅ | ❌ | ❌ |
| **Create Draft Orders & Receive Deliveries** | ✅ | ✅ | ❌ |
| **Approve / Place / Cancel Orders** | ✅ | ❌ | ❌ |
| **ABC Analysis & Dead Stock** | ✅ | ❌ | ❌ |
| **User Management** | ✅ | ❌ | ❌ |
| **Profile & Change Password** | ✅ | ✅ | ✅ |

---

## Tech Stack

- **Backend:** Python, FastAPI, Uvicorn, SQLAlchemy (ORM), Pydantic, PyJWT, bcrypt
- **Database:** SQLite (`inventory.db`)
- **Frontend:** Streamlit, Requests, Pandas, Altair

---

## Project Architecture

The application uses a **layered client–server architecture**. The Streamlit frontend communicates exclusively with the FastAPI backend via HTTP REST endpoints (`frontend/api_client.py`).

```text
Streamlit UI (frontend/)
        │  HTTP / JSON (JWT)
        ▼
API Routes & Auth (backend/app/api/)
        │
        ▼
Service Layer & ABC Strategies (backend/app/services/)
        │
        ▼
Repository Interfaces & SQLAlchemy Impls (backend/app/repositories/)
        │
        ▼
ORM Models & SQLite DB (backend/app/domain/ + core/database.py)
```

### Design Patterns Used
- **Repository Pattern:** Abstract interfaces (`irepositories/`) decoupled from SQLAlchemy implementations (`sqlalchemy/`) with soft-delete filtering (`deleted_date IS NULL`).
- **Strategy Pattern:** `IABCStrategy` (`backend/app/services/strategies/abc_strategy.py`) supports switching between `ValueBasedABCStrategy` and `FrequencyBasedABCStrategy`.
- **Singleton Pattern:** Thread-safe `DatabaseManager` (`backend/app/core/database.py`) manages a single SQLAlchemy engine and session factory.
- **Dependency Injection:** FastAPI `Depends()` (`backend/app/api/dependencies.py`) injects DB sessions, services, current user, and role guards.

---

## Project Structure

```text
auto_parts_inventory/
├── .streamlit/
│   └── config.toml                 # Streamlit theme settings
├── backend/
│   ├── __init__.py
│   └── app/
│       ├── main.py                 # FastAPI app, middleware, exception handler, lifespan
│       ├── seed.py                 # Automatic initial database seeding
│       ├── api/
│       │   ├── dependencies.py     # DI providers, JWT auth & RBAC guards
│       │   └── routes/             # auth, users, suppliers, parts, movements, orders, analytics
│       ├── core/
│       │   ├── config.py           # Environment configuration
│       │   ├── database.py         # Singleton DatabaseManager & SQLite setup
│       │   └── security.py         # bcrypt hashing & JWT helpers
│       ├── domain/
│       │   ├── models/             # SQLAlchemy models (User, Supplier, Part, PartCompatibility, StockMovement, Order, OrderItem)
│       │   └── schemas/            # Pydantic request/response schemas
│       ├── repositories/
│       │   ├── irepositories/      # Repository interfaces
│       │   └── sqlalchemy/         # SQLAlchemy repository implementations
│       └── services/
│           ├── *_service.py        # Business logic services
│           ├── exceptions.py       # Custom application exceptions
│           └── strategies/
│               └── abc_strategy.py # ABC classification strategies
├── frontend/
│   ├── api_client.py               # REST API client for Streamlit
│   ├── app.py                      # Login page, sidebar & role-based navigation
│   ├── components/
│   │   ├── theme.py                # Custom CSS styling
│   │   └── ui.py                   # Shared UI utilities
│   └── views/                      # dashboard, parts, stock_movements, orders, suppliers, abc_analysis, users, profile
├── .env                            # Local environment variables (gitignored)
├── .gitattributes
├── .gitignore
├── README.md
├── requirements.txt
└── run_app.py                      # Launches FastAPI backend and Streamlit frontend
```

---

## Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/Sevvalm/auto_parts_inventory.git
cd auto_parts_inventory
```

### 2. Create and Activate a Virtual Environment
**Windows:**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Create `.env` File
Create a `.env` file in the project root directory (`auto_parts_inventory/.env`):

```env
DATABASE_URL=sqlite:///./inventory.db
SECRET_KEY=swe307-automotive-inventory-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=480
API_BASE_URL=http://127.0.0.1:8000
```

---

## Running the Application

Make sure your virtual environment is activated, then start both the FastAPI backend and Streamlit frontend with a single command:

**Windows:**
```bash
.venv\Scripts\activate
python run_app.py
```

**macOS:**
```bash
source .venv/bin/activate
python3 run_app.py
```

- **Web Application (Streamlit):** `http://localhost:8501`
- **API Documentation (Swagger UI):** `http://127.0.0.1:8000/docs`

---

## Demo Accounts

On first startup, `backend/app/seed.py` automatically creates the SQLite database tables (`inventory.db`) and seeds sample users, suppliers, parts, vehicle compatibilities, stock movements, and orders.

| Role | Email | Password |
| :--- | :--- | :--- |
| **Admin** | `admin@autoservice.com` | `Admin123!` |
| **Warehouse Manager** | `warehouse@autoservice.com` | `Warehouse123!` |
| **Service Advisor** | `advisor@autoservice.com` | `Advisor123!` |