# Automotive Spare Parts Inventory Tracking and Analysis System

Term project for **SWE307 – Software Systems Analysis and Design**.

A web-based spare parts inventory tracking, supplier purchase order management, low-stock alerting, and ABC/dead-stock analytics system designed for small automotive repair shops and spare parts businesses.

---

## Table of Contents

- [Key Features](#key-features)
- [User Roles & Permissions](#user-roles--permissions)
- [Tech Stack](#tech-stack)
- [System Architecture](#system-architecture)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Setup & Installation](#setup--installation)
- [Running the Application](#running-the-application)
- [Running Tests](#running-tests)
- [Demo Accounts](#demo-accounts)
- [API Endpoints Overview](#api-endpoints-overview)
- [Screenshots](#screenshots)
- [Team Members & Roles](#team-members--roles)

---

## Key Features

- **Parts & Vehicle Compatibility Management:** Manage spare parts (`part_code`, `oem_code`, minimum stock, reorder point, purchase/sale prices, shelf location, default supplier) and search by code, name, OEM code, or compatible vehicle brand/model.
- **Stock Movements & Audit Trail:** Record stock inflows (`IN`), workshop service usage (`SERVICE_USE`), counter sales (`SALE`), customer returns (`RETURN`), and count adjustments (`COUNT_ADJ`). Prevents negative stock balances and supports CSV export.
- **Supplier & Purchase Order Lifecycle:** Manage suppliers (including average lead times) and track orders across `DRAFT` → `PLACED` (Admin approval) → `PARTIALLY_DELIVERED` / `DELIVERED` or `CANCELLED`. Receiving deliveries automatically increments part stock and logs `IN` movements.
- **Low-Stock Alerts & Quick Reorder:** Evaluates `current_stock <= reorder_point`, active open orders, and ABC criticality (`ABCClass.A`) to classify parts into `URGENT_ORDER`, `NORMAL_ORDER`, `ORDER_PENDING`, or `NO_ACTION`, with one-click draft order creation from the dashboard.
- **ABC Analysis & Dead Stock Detection:** Classifies parts into Class A, B, or C using **Value-Based** (`annual_usage_quantity * purchase_price`) or **Frequency-Based** Pareto strategies, computes stock turnover rates, and detects slow-moving/dead stock tying up capital.
- **Role-Based Access Control (RBAC) & Validation:** JWT Bearer authentication (`bcrypt` password hashing), strict Pydantic input validation with custom 422 error formatting, and soft-delete persistence (`deleted_date`) across all database entities.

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
| **User Management & Password Reset** | ✅ | ❌ | ❌ |
| **Profile & Change Own Password** | ✅ | ✅ | ✅ |

---

## Tech Stack

- **Language:** Python 3.10+
- **Backend:** FastAPI, Uvicorn, SQLAlchemy 2.x (ORM), Pydantic v2, PyJWT, bcrypt, python-dotenv
- **Database:** SQLite (`inventory.db`, with foreign keys enforced via `PRAGMA foreign_keys=ON`)
- **Frontend:** Streamlit, Requests, Pandas, Altair
- **Testing:** Python `unittest` + FastAPI `TestClient`

---

## System Architecture

The system follows a **layered client–server architecture**. The Streamlit frontend (`frontend/`) acts strictly as a presentation layer and communicates exclusively with the FastAPI backend (`backend/`) via JSON over HTTP REST (`frontend/api_client.py`).

```text
+-------------------------------------------------------------------+
|                  Streamlit Frontend (frontend/)                   |
|   Views (views/*.py) • Components (components/) • api_client.py   |
+-------------------------------------------------------------------+
                                  |
                        HTTP / JSON (JWT Bearer)
                                  v
+-------------------------------------------------------------------+
|                    API Layer (backend/app/api/)                   |
|    FastAPI Routes (routes/*.py) • DI, JWT & RBAC (dependencies.py)|
+-------------------------------------------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|                 Service Layer (backend/app/services/)             |
|   Business Logic (*_service.py) • Exceptions • ABC Strategies     |
+-------------------------------------------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|             Repository Layer (backend/app/repositories/)          |
|    Abstract Interfaces (irepositories/) • SQLAlchemy Impls        |
+-------------------------------------------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|           Domain & Data Layer (backend/app/domain/ + core/)       |
|   ORM Models (models/) • Pydantic Schemas (schemas/) • SQLite DB  |
+-------------------------------------------------------------------+
```

### Design Patterns Applied

- **Repository Pattern:** Abstract interfaces in `backend/app/repositories/irepositories/` decouple business logic from persistence, implemented by SQLAlchemy repositories in `backend/app/repositories/sqlalchemy/` with consistent soft-delete filtering (`deleted_date IS NULL`).
- **Strategy Pattern:** `IABCStrategy` in `backend/app/services/strategies/abc_strategy.py` allows runtime switching between `ValueBasedABCStrategy` and `FrequencyBasedABCStrategy`.
- **Singleton Pattern:** Thread-safe `DatabaseManager` in `backend/app/core/database.py` manages a single SQLAlchemy engine and session factory across the application.
- **Dependency Injection:** FastAPI `Depends()` providers in `backend/app/api/dependencies.py` inject database sessions, repository-backed services, authenticated users, and role-based permission guards.

---

## Project Structure

```text
auto_parts_inventory/
├── .streamlit/
│   └── config.toml                     # Streamlit theme configuration
├── backend/
│   ├── __init__.py
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                     # FastAPI app, CORS, exception handlers, lifespan
│   │   ├── seed.py                     # Automatic initial database seeding on startup
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── dependencies.py         # Service providers, JWT auth & RBAC dependencies
│   │   │   └── routes/
│   │   │       ├── __init__.py
│   │   │       ├── analytics.py        # Dashboard KPIs, alerts, ABC analysis, dead stock
│   │   │       ├── auth.py             # Login, current user profile, password change
│   │   │       ├── movements.py        # Stock movement listing and creation
│   │   │       ├── orders.py           # Order creation, approval, cancellation, receipt
│   │   │       ├── parts.py            # Spare parts CRUD & vehicle compatibilities
│   │   │       ├── suppliers.py        # Supplier CRUD endpoints
│   │   │       └── users.py            # Admin user management & password reset
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py               # Environment settings loader
│   │   │   ├── database.py             # Singleton DatabaseManager & SQLite setup
│   │   │   └── security.py             # bcrypt password hashing & JWT token helpers
│   │   ├── domain/
│   │   │   ├── __init__.py
│   │   │   ├── models/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── base.py             # BaseEntity (id, timestamps, soft-delete)
│   │   │   │   ├── enums.py            # UserRole, ABCClass, OrderStatus, MovementType
│   │   │   │   ├── order.py            # Order & OrderItem models
│   │   │   │   ├── part.py             # Part model with DB check constraints
│   │   │   │   ├── part_compatibility.py
│   │   │   │   ├── stock_movement.py   # StockMovement model
│   │   │   │   ├── supplier.py         # Supplier model
│   │   │   │   └── user.py             # User model
│   │   │   └── schemas/
│   │   │       ├── __init__.py
│   │   │       ├── analytics.py        # Analytics & alert response schemas
│   │   │       ├── auth.py             # Login, Token, ChangePassword schemas
│   │   │       ├── order.py            # Order & delivery receipt schemas
│   │   │       ├── part.py             # Part & compatibility schemas
│   │   │       ├── stock_movement.py   # StockMovement schemas
│   │   │       ├── supplier.py         # Supplier schemas
│   │   │       ├── user.py             # User & password reset schemas
│   │   │       └── validators.py       # Shared Pydantic field validators
│   │   ├── repositories/
│   │   │   ├── __init__.py
│   │   │   ├── irepositories/          # Abstract repository interfaces
│   │   │   │   ├── __init__.py
│   │   │   │   ├── base_repo.py
│   │   │   │   ├── movement_repo.py
│   │   │   │   ├── order_repo.py
│   │   │   │   ├── part_repo.py
│   │   │   │   ├── supplier_repo.py
│   │   │   │   └── user_repo.py
│   │   │   └── sqlalchemy/             # SQLAlchemy repository implementations
│   │   │       ├── __init__.py
│   │   │       ├── base_repo_impl.py
│   │   │       ├── movement_repo_impl.py
│   │   │       ├── order_repo_impl.py
│   │   │       ├── part_repo_impl.py
│   │   │       ├── supplier_repo_impl.py
│   │   │       └── user_repo_impl.py
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── analytics_service.py    # Alerts, ABC, dead stock & dashboard KPIs
│   │       ├── auth_service.py         # Authentication & password updates
│   │       ├── exceptions.py           # Custom HTTP-mapped AppError classes
│   │       ├── movement_service.py     # Stock movement validation & stock updates
│   │       ├── order_service.py        # Order lifecycle & partial/full receipts
│   │       ├── part_service.py         # Parts & compatibility business logic
│   │       ├── supplier_service.py     # Supplier management business logic
│   │       ├── user_service.py         # User CRUD & last-admin protection
│   │       └── strategies/
│   │           ├── __init__.py
│   │           └── abc_strategy.py     # Value-based & frequency-based ABC strategies
│   └── tests/
│       └── test_validation.py          # API input validation & business rule tests
├── frontend/
│   ├── api_client.py                   # REST API client & session error handling
│   ├── app.py                          # Entry point, login screen, sidebar navigation
│   ├── components/
│   │   ├── __init__.py
│   │   ├── theme.py                    # Custom CSS theme & status pill styles
│   │   └── ui.py                       # Confirm dialog, CSV export, role guard helpers
│   └── views/
│       ├── abc_analysis.py             # ABC classification charts & dead stock view
│       ├── dashboard.py                # KPIs, low-stock alerts, quick draft orders
│       ├── orders.py                   # Purchase order creation, approval & receiving
│       ├── parts.py                    # Parts catalog, search & compatibility editor
│       ├── profile.py                  # User profile & password change
│       ├── stock_movements.py          # Movement entry form & filterable history
│       ├── suppliers.py                # Supplier directory & management
│       └── users.py                    # Admin user & role management
├── .env.example                        # Example environment configuration template
├── README.md
├── requirements.txt
└── run_app.py                          # Launcher script for FastAPI + Streamlit
```

---

## Prerequisites

- **Python:** `3.10` or higher (recommended: `Python 3.11` or `3.12`)
- **pip:** Python package manager
- **Git:** For cloning the repository

Verify your Python version:

```bash
python --version
```

---

## Setup & Installation

### 1. Clone the Repository

```bash
git clone https://github.com/Sevvalm/auto_parts_inventory.git
cd auto_parts_inventory
```

### 2. Create and Activate a Virtual Environment

**Windows (PowerShell / CMD):**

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

### 4. Configure Environment Variables (`.env.example` → `.env`)

Create a `.env` file in the project root directory by copying `.env.example`:

**Windows:**

```bash
copy .env.example .env
```

**macOS / Linux:**

```bash
cp .env.example .env
```

If `.env.example` is not yet present locally, use the following template for both `.env.example` and `.env`:

```env
# Database connection string
DATABASE_URL=sqlite:///./inventory.db

# JWT signing configuration (replace SECRET_KEY with a strong random string in production)
SECRET_KEY=change-this-to-a-secure-random-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=480

# Backend URL used by the Streamlit frontend
API_BASE_URL=http://127.0.0.1:8000

# Optional: set to "true" to show demo login credentials on the login page
SHOW_DEMO_ACCOUNTS=false
```

---

## Running the Application

Make sure your virtual environment is activated, then start both the FastAPI backend and the Streamlit frontend with a single command from the repository root:

```bash
python run_app.py
```

Alternatively, you can run the backend and frontend in separate terminals:

```bash
# Terminal 1: FastAPI backend
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload

# Terminal 2: Streamlit frontend
streamlit run frontend/app.py
```

Once running:

- **Web Application (Streamlit UI):** `http://localhost:8501`
- **API Documentation (Swagger UI):** `http://127.0.0.1:8000/docs`
- **Health Check Endpoint:** `http://127.0.0.1:8000/health`

---

## Running Tests

The automated test suite in `backend/tests/test_validation.py` runs against an isolated temporary SQLite database and tests authentication, user/part/supplier/movement/order input validation, and structured `422` validation responses.

Run all tests from the project root directory:

```bash
python -m unittest discover -s backend/tests -v
```

Or run the validation test module directly:

```bash
python -m unittest backend/tests/test_validation.py -v
```

---

## Demo Accounts

On initial startup, `backend/app/seed.py` automatically creates the SQLite schema (`inventory.db`) and seeds sample users, suppliers, spare parts, vehicle compatibilities, stock movements, purchase orders, and initial ABC classifications.

| Role | Email | Password |
| :--- | :--- | :--- |
| **Admin** | `admin@autoservice.com` | `Admin123!` |
| **Warehouse Manager** | `warehouse@autoservice.com` | `Warehouse123!` |
| **Service Advisor** | `advisor@autoservice.com` | `Advisor123!` |

---

## API Endpoints Overview

| Group | Prefix | Endpoints |
| :--- | :--- | :--- |
| **System** | `/` | `GET /`, `GET /health` |
| **Authentication** | `/api/auth` | `POST /login`, `GET /me`, `POST /change-password` |
| **Users** | `/api/users` | `GET /`, `GET /{id}`, `POST /`, `PUT /{id}`, `PATCH /{id}/reset-password`, `DELETE /{id}` |
| **Suppliers** | `/api/suppliers` | `GET /`, `GET /{id}`, `POST /`, `PUT /{id}`, `DELETE /{id}` |
| **Parts** | `/api/parts` | `GET /`, `GET /{id}`, `POST /`, `PUT /{id}`, `DELETE /{id}`, `POST /{id}/compatibilities`, `DELETE /{id}/compatibilities/{comp_id}` |
| **Stock Movements** | `/api/movements` | `GET /`, `POST /` |
| **Orders** | `/api/orders` | `GET /`, `GET /{id}`, `POST /`, `POST /{id}/place`, `POST /{id}/cancel`, `POST /{id}/receive` |
| **Analytics & Alerts** | `/api/analytics` | `GET /dashboard`, `GET /alerts`, `POST /abc`, `GET /dead-stock` |

---

## Team Members & Roles

| # | Name | Role | Main Responsibilities |
| :---: | :--- | :--- | :--- |
| 1 | **Tuana** | Project Manager | Project planning, SDLC/WBS/PERT/Gantt coordination, Executive Summary, Role & Contribution Matrix, AI Usage Statement, slides & video coordination |
| 2 | **Emirhan** | Business Analyst | Fact-finding & industry interviews, problem/scope/stakeholders, requirements analysis, use cases, user stories, decision tables, documentation |
| 3 | **Dila** | System Architect | UML diagrams (Class, Sequence, State Machine, Component, Deployment), system architecture, data model, security/KVKK, ABC & alert logic design |
| 4 | **Şevval** | Backend Developer | SQLite database & SQLAlchemy models, repository & service layers, FastAPI REST API endpoints, JWT authentication & RBAC, validation tests |
| 5 | **İlayda** | Frontend & UX/UI Developer | UI/UX design, user flows, Streamlit views, custom theme & styling, REST API integration (`frontend/`) |
| 6 | **Tunahan** | QA / Test Engineer & Literature Researcher | Academic literature review & references, DFD & activity diagrams, test scenarios, test execution & verification |
| 7 | **Ömer** | Value / Finance Analyst | Feasibility analysis, alternative approaches & weighted decision matrix, Function Point & COCOMO effort estimation, NPV / ROI / payback analysis |