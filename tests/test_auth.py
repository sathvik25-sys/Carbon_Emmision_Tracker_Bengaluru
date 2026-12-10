"""
Unit and API tests for user authentication, registration, session cookies, and login UI.
"""

import os
import tempfile
import unittest
from starlette.testclient import TestClient

import auth
from app import app


class TestAuthModule(unittest.TestCase):
    """Tests for SQLite user creation, password hashing, and session tokens."""

    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp_dir.name, "test_users.db")
        auth.init_db(self.db_path)

    def tearDown(self):
        self.tmp_dir.cleanup()

    def test_demo_user_seeded(self):
        user = auth.authenticate_user("student@bengaluru.edu", "Bengaluru@2026", db_path=self.db_path)
        self.assertIsNotNone(user)
        self.assertEqual(user["full_name"], "Bengaluru Student")

    def test_create_and_authenticate_user(self):
        created = auth.create_user("Ananya Rao", "ananya@example.com", "secret123", db_path=self.db_path)
        self.assertEqual(created["email"], "ananya@example.com")

        # Valid login
        authed = auth.authenticate_user("ananya@example.com", "secret123", db_path=self.db_path)
        self.assertIsNotNone(authed)
        self.assertEqual(authed["full_name"], "Ananya Rao")

        # Wrong password
        self.assertIsNone(auth.authenticate_user("ananya@example.com", "wrongpass", db_path=self.db_path))

    def test_duplicate_email_rejected(self):
        auth.create_user("User One", "dup@example.com", "pass1234", db_path=self.db_path)
        with self.assertRaises(ValueError):
            auth.create_user("User Two", "DUP@example.com", "pass5678", db_path=self.db_path)

    def test_invalid_registration_inputs(self):
        with self.assertRaises(ValueError):
            auth.create_user("A", "valid@example.com", "pass1234", db_path=self.db_path)
        with self.assertRaises(ValueError):
            auth.create_user("Valid Name", "not-an-email", "pass1234", db_path=self.db_path)
        with self.assertRaises(ValueError):
            auth.create_user("Valid Name", "valid@example.com", "123", db_path=self.db_path)

    def test_session_token_roundtrip_and_tamper_detection(self):
        token = auth.create_session_token({"id": 7, "full_name": "Kiran", "email": "k@example.com", "role": "student"})
        verified = auth.verify_session_token(token)
        self.assertIsNotNone(verified)
        self.assertEqual(verified["id"], 7)
        self.assertEqual(verified["email"], "k@example.com")

        # Tampered token must fail verification
        tampered = token[:-4] + "abcd"
        self.assertIsNone(auth.verify_session_token(tampered))


class TestAuthAPI(unittest.TestCase):
    """Integration tests for /login, /register, and /api/auth/* endpoints."""

    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.orig_db_path = auth.DB_PATH
        self.test_db = os.path.join(self.tmp_dir.name, "api_users.db")
        auth.init_db(self.test_db)

        # Point auth helpers to isolated temp DB during test
        self._orig_create_defaults = auth.create_user.__defaults__
        self._orig_auth_defaults = auth.authenticate_user.__defaults__
        auth.create_user.__defaults__ = (self.test_db,)
        auth.authenticate_user.__defaults__ = (self.test_db,)

        self.client = TestClient(app)

    def tearDown(self):
        auth.create_user.__defaults__ = self._orig_create_defaults
        auth.authenticate_user.__defaults__ = self._orig_auth_defaults
        self.tmp_dir.cleanup()

    def test_login_and_register_pages_render(self):
        res_login = self.client.get("/login")
        self.assertEqual(res_login.status_code, 200)
        self.assertIn("Sign In to Tracker", res_login.text)
        self.assertIn("student@bengaluru.edu", res_login.text)

        res_reg = self.client.get("/register")
        self.assertEqual(res_reg.status_code, 200)
        self.assertIn("Create Student Account", res_reg.text)

    def test_register_login_logout_flow(self):
        # Initially unauthenticated
        me_before = self.client.get("/api/auth/me").json()
        self.assertFalse(me_before["authenticated"])

        # Register new account
        reg_res = self.client.post("/api/auth/register", json={
            "full_name": "Priya Nair",
            "email": "priya@bengaluru.in",
            "password": "mysecurepassword",
        })
        self.assertEqual(reg_res.status_code, 200)
        self.assertEqual(reg_res.json()["user"]["full_name"], "Priya Nair")

        # Session cookie should authenticate /api/auth/me and show name on /
        me_after = self.client.get("/api/auth/me").json()
        self.assertTrue(me_after["authenticated"])
        self.assertEqual(me_after["user"]["email"], "priya@bengaluru.in")

        home_res = self.client.get("/")
        self.assertEqual(home_res.status_code, 200)
        self.assertIn("Priya Nair", home_res.text)
        self.assertIn("Logout", home_res.text)

        # Logout
        logout_res = self.client.post("/api/auth/logout")
        self.assertEqual(logout_res.status_code, 200)
        me_logged_out = self.client.get("/api/auth/me").json()
        self.assertFalse(me_logged_out["authenticated"])

        # Login with wrong password fails
        bad_login = self.client.post("/api/auth/login", json={
            "email": "priya@bengaluru.in",
            "password": "wrongpassword",
        })
        self.assertEqual(bad_login.status_code, 401)

        # Login with demo account succeeds
        demo_login = self.client.post("/api/auth/login", json={
            "email": "student@bengaluru.edu",
            "password": "Bengaluru@2026",
        })
        self.assertEqual(demo_login.status_code, 200)
        self.assertEqual(demo_login.json()["user"]["full_name"], "Bengaluru Student")


if __name__ == "__main__":
    unittest.main()
