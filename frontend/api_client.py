import os
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")

PAGE_LIMIT = 100
TIMEOUT = 10

def flash(msg: str, kind: str = "success"):
    """kind: success | error | warning | info"""
    st.session_state["_flash"] = (kind, msg)


def show_flash():
    item = st.session_state.pop("_flash", None)
    if item:
        kind, msg = item
        getattr(st, kind, st.info)(msg)


def _headers() -> dict:
    token = st.session_state.get("access_token")
    return {"Authorization": f"Bearer {token}"} if token else {}


def _extract_error(resp: requests.Response) -> str:
    try:
        data = resp.json()
        detail = data.get("detail")
        if isinstance(detail, str):
            return detail
        if isinstance(detail, list) and detail:
            messages = [err.get("msg", "Validation error") for err in detail if isinstance(err, dict)]
            if messages:
                return " | ".join(messages)
    except Exception:
        pass
    return f"Request failed (HTTP {resp.status_code})."


def api_request(method: str, path: str, params: dict = None, json_data: dict = None):
    url = f"{BASE_URL}{path}"
    try:
        resp = requests.request(
            method=method,
            url=url,
            headers=_headers(),
            params=params,
            json=json_data,
            timeout=TIMEOUT,
        )
    except requests.exceptions.ConnectionError:
        return False, None, f"Cannot reach the backend at {BASE_URL}. Is Uvicorn running?"
    except requests.exceptions.Timeout:
        return False, None, "The backend took too long to respond. Please try again."
    except Exception as e:
        return False, None, f"Connection error: {e}"

    if resp.status_code == 401 and path != "/api/auth/login":
        st.session_state.clear()
        flash("Your session has expired. Please sign in again.", "warning")
        st.rerun()

    if resp.status_code == 204:
        return True, None, None

    if 200 <= resp.status_code < 300:
        try:
            return True, resp.json(), None
        except ValueError:
            return True, None, None

    return False, None, _extract_error(resp)


# Auth
def login(email: str, password: str):
    return api_request("POST", "/api/auth/login", json_data={"email": email, "password": password})


def get_me():
    return api_request("GET", "/api/auth/me")


def change_password(current_password: str, new_password: str):
    return api_request(
        "POST",
        "/api/auth/change-password",
        json_data={"current_password": current_password, "new_password": new_password},
    )


# Analytics
def get_dashboard_kpis():
    return api_request("GET", "/api/analytics/dashboard")


def get_alerts(include_no_action: bool = False):
    return api_request("GET", "/api/analytics/alerts", params={"include_no_action": include_no_action})


def run_abc_analysis(method: str = "VALUE_BASED", days: int = 365):
    return api_request("POST", "/api/analytics/abc", params={"method": method, "days": days})


def get_dead_stock(inactive_days: int = 60):
    return api_request("GET", "/api/analytics/dead-stock", params={"inactive_days": inactive_days})


# Parts
def get_parts(query: str = "", brand: str = "", model: str = ""):
    params = {"skip": 0, "limit": PAGE_LIMIT}
    if query:
        params["query"] = query
    if brand:
        params["brand"] = brand
    if model:
        params["model"] = model
    return api_request("GET", "/api/parts", params=params)


def create_part(payload: dict):
    return api_request("POST", "/api/parts", json_data=payload)


def update_part(part_id: int, payload: dict):
    return api_request("PUT", f"/api/parts/{part_id}", json_data=payload)


def delete_part(part_id: int):
    return api_request("DELETE", f"/api/parts/{part_id}")


def add_compatibility(part_id: int, brand: str, model: str, year_range: str):
    return api_request(
        "POST",
        f"/api/parts/{part_id}/compatibilities",
        json_data={"brand": brand, "model": model, "year_range": year_range},
    )


def delete_compatibility(part_id: int, comp_id: int):
    return api_request("DELETE", f"/api/parts/{part_id}/compatibilities/{comp_id}")


# Suppliers
def get_suppliers(query: str = ""):
    params = {"skip": 0, "limit": PAGE_LIMIT}
    if query:
        params["query"] = query
    return api_request("GET", "/api/suppliers", params=params)


def create_supplier(payload: dict):
    return api_request("POST", "/api/suppliers", json_data=payload)


def update_supplier(supplier_id: int, payload: dict):
    return api_request("PUT", f"/api/suppliers/{supplier_id}", json_data=payload)


def delete_supplier(supplier_id: int):
    return api_request("DELETE", f"/api/suppliers/{supplier_id}")


# Stock movements
def get_movements(part_id: int = None, movement_type: str = None):
    params = {"skip": 0, "limit": PAGE_LIMIT}
    if part_id:
        params["part_id"] = part_id
    if movement_type:
        params["movement_type"] = movement_type
    return api_request("GET", "/api/movements", params=params)


def create_movement(payload: dict):
    return api_request("POST", "/api/movements", json_data=payload)


# Orders
def get_orders(status: str = ""):
    params = {"skip": 0, "limit": PAGE_LIMIT}
    if status:
        params["status"] = status
    return api_request("GET", "/api/orders", params=params)


def create_order(supplier_id: int, items: list):
    return api_request("POST", "/api/orders", json_data={"supplier_id": supplier_id, "items": items})


def place_order(order_id: int):
    return api_request("POST", f"/api/orders/{order_id}/place")


def cancel_order(order_id: int):
    return api_request("POST", f"/api/orders/{order_id}/cancel")


def receive_order(order_id: int, items: list):
    return api_request("POST", f"/api/orders/{order_id}/receive", json_data={"items": items})


# Users (Admin)
def get_users():
    return api_request("GET", "/api/users", params={"skip": 0, "limit": PAGE_LIMIT})


def create_user(payload: dict):
    return api_request("POST", "/api/users", json_data=payload)


def update_user(user_id: int, payload: dict):
    return api_request("PUT", f"/api/users/{user_id}", json_data=payload)


def reset_user_password(user_id: int, new_password: str):
    return api_request("PATCH", f"/api/users/{user_id}/reset-password", json_data={"new_password": new_password})


def delete_user(user_id: int):
    return api_request("DELETE", f"/api/users/{user_id}")