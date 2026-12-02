import os
import tempfile
import unittest
from fastapi.testclient import TestClient


class ValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        fd, cls.db_path = tempfile.mkstemp(prefix="test_inventory_", suffix=".db")
        os.close(fd)
        os.environ["DATABASE_URL"] = f"sqlite:///{cls.db_path}"

        from backend.app.core.database import db_manager
        from backend.app.main import app

        cls.db_manager = db_manager
        cls.client = TestClient(app)
        cls.client.__enter__()

        login_resp = cls.client.post(
            "/api/auth/login",
            json={"email": "admin@autoservice.com", "password": "Admin123!"},
        )
        assert login_resp.status_code == 200, login_resp.text
        token = login_resp.json()["access_token"]
        cls.headers = {"Authorization": f"Bearer {token}"}

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.__exit__(None, None, None)
        cls.db_manager.engine.dispose()
        try:
            if os.path.exists(cls.db_path):
                os.remove(cls.db_path)
        except OSError:
            pass

    def test_login_validation(self) -> None:
        resp_bad_email = self.client.post(
            "/api/auth/login",
            json={"email": "invalid-email", "password": "Admin123!"},
        )
        self.assertEqual(resp_bad_email.status_code, 422)

        resp_space_pw = self.client.post(
            "/api/auth/login",
            json={"email": "admin@autoservice.com", "password": "   "},
        )
        self.assertEqual(resp_space_pw.status_code, 422)

        resp_ok = self.client.post(
            "/api/auth/login",
            json={"email": "  ADMIN@autoservice.com  ", "password": "Admin123!"},
        )
        self.assertEqual(resp_ok.status_code, 200)

    def test_create_user_validation(self) -> None:
        invalid_payloads = [
            {"email": "onlyemail@autoservice.com"},
            {
                "name": "",
                "surname": "Doe",
                "email": "u1@autoservice.com",
                "role": "SERVICE_ADVISOR",
                "password": "Password1",
            },
            {
                "name": "   ",
                "surname": "Doe",
                "email": "u2@autoservice.com",
                "role": "SERVICE_ADVISOR",
                "password": "Password1",
            },
            {
                "name": "Jane",
                "surname": "   ",
                "email": "u3@autoservice.com",
                "role": "SERVICE_ADVISOR",
                "password": "Password1",
            },
            {
                "name": "Jane",
                "surname": "Doe",
                "email": "u4@autoservice.com",
                "role": "SERVICE_ADVISOR",
                "password": "      ",
            },
            {
                "name": "Jane",
                "surname": "Doe",
                "email": "u5@autoservice.com",
                "role": "SERVICE_ADVISOR",
                "password": "  Pass123  ",
            },
            {
                "name": "Jane",
                "surname": "Doe",
                "email": "u6@autoservice.com",
                "role": "SERVICE_ADVISOR",
                "password": "12345",
            },
            {
                "name": "Jane",
                "surname": "Doe",
                "email": "bad-email",
                "role": "SERVICE_ADVISOR",
                "password": "Password1",
            },
        ]

        for payload in invalid_payloads:
            resp = self.client.post("/api/users", json=payload, headers=self.headers)
            self.assertEqual(resp.status_code, 422, msg=f"Payload should fail: {payload}")

        valid_resp = self.client.post(
            "/api/users",
            json={
                "name": "  Jane  ",
                "surname": "  Doe  ",
                "email": "  JANE@autoservice.com  ",
                "role": "SERVICE_ADVISOR",
                "password": "Password1",
            },
            headers=self.headers,
        )
        self.assertEqual(valid_resp.status_code, 201, valid_resp.text)
        data = valid_resp.json()
        self.assertEqual(data["name"], "Jane")
        self.assertEqual(data["surname"], "Doe")
        self.assertEqual(data["email"], "jane@autoservice.com")

    def test_update_user_validation(self) -> None:
        create_resp = self.client.post(
            "/api/users",
            json={
                "name": "Mark",
                "surname": "Taylor",
                "email": "upd_user@autoservice.com",
                "role": "WAREHOUSE_MANAGER",
                "password": "Password1",
            },
            headers=self.headers,
        )
        self.assertEqual(create_resp.status_code, 201, create_resp.text)
        user_id = create_resp.json()["id"]

        for payload in (
            {},
            {"name": None},
            {"name": "   "},
            {"surname": "   "},
            {"email": "   "},
        ):
            resp = self.client.put(
                f"/api/users/{user_id}", json=payload, headers=self.headers
            )
            self.assertEqual(resp.status_code, 422, msg=f"Update should fail: {payload}")

        me_resp = self.client.get("/api/auth/me", headers=self.headers)
        admin_id = me_resp.json()["id"]
        demote_resp = self.client.put(
            f"/api/users/{admin_id}",
            json={"role": "SERVICE_ADVISOR"},
            headers=self.headers,
        )
        self.assertEqual(demote_resp.status_code, 400)

    def test_password_change_and_reset_validation(self) -> None:
        same_pw_resp = self.client.post(
            "/api/auth/change-password",
            json={"current_password": "Admin123!", "new_password": "Admin123!"},
            headers=self.headers,
        )
        self.assertEqual(same_pw_resp.status_code, 422)

        space_pw_resp = self.client.post(
            "/api/auth/change-password",
            json={"current_password": "Admin123!", "new_password": "      "},
            headers=self.headers,
        )
        self.assertEqual(space_pw_resp.status_code, 422)

        create_resp = self.client.post(
            "/api/users",
            json={
                "name": "Paul",
                "surname": "Reed",
                "email": "pw_user@autoservice.com",
                "role": "SERVICE_ADVISOR",
                "password": "Password1",
            },
            headers=self.headers,
        )
        self.assertEqual(create_resp.status_code, 201, create_resp.text)
        user_id = create_resp.json()["id"]

        for bad_pw in ("      ", "  NewPass1  ", "123"):
            reset_resp = self.client.patch(
                f"/api/users/{user_id}/reset-password",
                json={"new_password": bad_pw},
                headers=self.headers,
            )
            self.assertEqual(reset_resp.status_code, 422)

        ok_reset = self.client.patch(
            f"/api/users/{user_id}/reset-password",
            json={"new_password": "NewPass1!"},
            headers=self.headers,
        )
        self.assertEqual(ok_reset.status_code, 200)

    def test_supplier_validation(self) -> None:
        bad_name = self.client.post(
            "/api/suppliers",
            json={"name": "   "},
            headers=self.headers,
        )
        self.assertEqual(bad_name.status_code, 422)

        bad_email = self.client.post(
            "/api/suppliers",
            json={"name": "Test Sup", "email": "invalid"},
            headers=self.headers,
        )
        self.assertEqual(bad_email.status_code, 422)

        create_resp = self.client.post(
            "/api/suppliers",
            json={
                "name": "  Marmara Supply  ",
                "phone": "   ",
                "email": "   ",
                "avg_lead_time_days": 3,
            },
            headers=self.headers,
        )
        self.assertEqual(create_resp.status_code, 201, create_resp.text)
        sup_data = create_resp.json()
        self.assertEqual(sup_data["name"], "Marmara Supply")
        self.assertIsNone(sup_data["phone"])
        self.assertIsNone(sup_data["email"])

        sup_id = sup_data["id"]
        for payload in ({}, {"name": None}, {"name": "   "}):
            resp = self.client.put(
                f"/api/suppliers/{sup_id}", json=payload, headers=self.headers
            )
            self.assertEqual(resp.status_code, 422)

        upd_set = self.client.put(
            f"/api/suppliers/{sup_id}",
            json={"phone": "+90 212 555 0000", "email": "TEST@sup.com"},
            headers=self.headers,
        )
        self.assertEqual(upd_set.status_code, 200)
        self.assertEqual(upd_set.json()["email"], "test@sup.com")

        upd_clear = self.client.put(
            f"/api/suppliers/{sup_id}",
            json={"phone": "   ", "email": ""},
            headers=self.headers,
        )
        self.assertEqual(upd_clear.status_code, 200)
        self.assertIsNone(upd_clear.json()["phone"])
        self.assertIsNone(upd_clear.json()["email"])

    def test_part_and_compatibility_validation(self) -> None:
        for payload in (
            {"part_code": "   ", "name": "Brake", "unit": "Piece"},
            {"part_code": "TST-001", "name": "   ", "unit": "Piece"},
            {"part_code": "TST-001", "name": "Brake", "unit": "   "},
            {
                "part_code": "TST-001",
                "name": "Brake",
                "unit": "Piece",
                "compatibilities": [{"brand": "   ", "model": "Clio"}],
            },
        ):
            resp = self.client.post("/api/parts", json=payload, headers=self.headers)
            self.assertEqual(resp.status_code, 422)

        create_resp = self.client.post(
            "/api/parts",
            json={
                "part_code": "  TST-001  ",
                "name": "  Test Part  ",
                "oem_code": "   ",
                "unit": "  Piece  ",
                "shelf_location": "   ",
            },
            headers=self.headers,
        )
        self.assertEqual(create_resp.status_code, 201, create_resp.text)
        part_data = create_resp.json()
        self.assertEqual(part_data["part_code"], "TST-001")
        self.assertEqual(part_data["name"], "Test Part")
        self.assertIsNone(part_data["oem_code"])
        self.assertIsNone(part_data["shelf_location"])

        part_id = part_data["id"]
        for payload in ({}, {"name": None}, {"name": "   "}):
            resp = self.client.put(
                f"/api/parts/{part_id}", json=payload, headers=self.headers
            )
            self.assertEqual(resp.status_code, 422)

    def test_movement_and_order_validation(self) -> None:
        parts = self.client.get("/api/parts", headers=self.headers).json()
        part_id = parts[0]["id"]

        zero_mov = self.client.post(
            "/api/movements",
            json={"part_id": part_id, "movement_type": "SALE", "quantity": 0},
            headers=self.headers,
        )
        self.assertEqual(zero_mov.status_code, 422)

        neg_mov = self.client.post(
            "/api/movements",
            json={"part_id": part_id, "movement_type": "SALE", "quantity": -1},
            headers=self.headers,
        )
        self.assertEqual(neg_mov.status_code, 422)

        ok_mov = self.client.post(
            "/api/movements",
            json={
                "part_id": part_id,
                "movement_type": "IN",
                "quantity": 1,
                "note": "   ",
            },
            headers=self.headers,
        )
        self.assertEqual(ok_mov.status_code, 201)
        self.assertIsNone(ok_mov.json()["note"])

        suppliers = self.client.get("/api/suppliers", headers=self.headers).json()
        sup_id = suppliers[0]["id"]

        dup_order = self.client.post(
            "/api/orders",
            json={
                "supplier_id": sup_id,
                "items": [
                    {"part_id": part_id, "quantity": 2},
                    {"part_id": part_id, "quantity": 3},
                ],
            },
            headers=self.headers,
        )
        self.assertEqual(dup_order.status_code, 422)

        placed_orders = self.client.get(
            "/api/orders?status=PLACED", headers=self.headers
        ).json()
        order_id = placed_orders[0]["id"]
        order_item_id = placed_orders[0]["items"][0]["id"]

        dup_recv = self.client.post(
            f"/api/orders/{order_id}/receive",
            json={
                "items": [
                    {"order_item_id": order_item_id, "received_quantity": 1},
                    {"order_item_id": order_item_id, "received_quantity": 1},
                ]
            },
            headers=self.headers,
        )
        self.assertEqual(dup_recv.status_code, 422)

    def test_validation_error_response_format(self) -> None:
        resp = self.client.post(
            "/api/users",
            json={
                "name": "   ",
                "surname": "Doe",
                "email": "bad",
                "role": "ADMIN",
                "password": "Password1",
            },
            headers=self.headers,
        )
        self.assertEqual(resp.status_code, 422)
        body = resp.json()
        self.assertIn("detail", body)
        self.assertIsInstance(body["detail"], list)
        self.assertGreaterEqual(len(body["detail"]), 2)
        for err in body["detail"]:
            self.assertIn("type", err)
            self.assertIn("loc", err)
            self.assertIn("msg", err)
            self.assertFalse(err["msg"].startswith("Value error, "))