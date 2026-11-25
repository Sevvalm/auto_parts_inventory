# Automotive Spare Parts Inventory Tracking and Analysis System

Term project for **SWE307 – Software Systems Analysis and Design**.  
A web-based inventory tracking, supplier order management, low-stock alerting (ROP & Decision Table), and ABC analysis system designed for small automotive repair shops and spare part businesses.

## Tech Stack
- **Backend:** FastAPI, SQLAlchemy (ORM), SQLite
- **Frontend:** Streamlit
- **Testing:** Pytest

## Project Architecture
The backend follows a clean layered architecture separated from the frontend:
- `frontend/`: Streamlit UI communicating exclusively via HTTP REST API
- `backend/app/api/`: REST endpoints and dependency injection
- `backend/app/services/`: Business logic and Strategy pattern implementations (ABC Analysis)
- `backend/app/repositories/`: Abstract interfaces (`irepositories`) and SQLAlchemy implementations
- `backend/app/domain/`: SQLAlchemy ORM models and Pydantic schemas
- `backend/app/core/`: Configuration, database connection (Singleton), and security utilities

## Setup

### 1. Create and Activate Virtual Environment
```bash
python -m venv .venv