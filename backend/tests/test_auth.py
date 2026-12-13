import unittest
from starlette.testclient import TestClient
from app.main import app
from app.database import Base, engine

class TestAuth(unittest.TestCase):
    def setUp(self):
        # Reset database tables before each test for clean isolation
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
        
        self.client = TestClient(app)
        self.test_user = {
            "full_name": "Alice Smith",
            "email": "alice@example.com",
            "password": "SecurePassword123!"
        }

    def test_register_user_success(self):
        response = self.client.post("/api/auth/register", json=self.test_user)
        self.assertEqual(response.status_code, 201)
        
        data = response.json()
        self.assertEqual(data["email"], "alice@example.com")
        self.assertEqual(data["full_name"], "Alice Smith")
        self.assertEqual(data["role"], "user")
        self.assertNotIn("password", data)

    def test_register_user_duplicate_email(self):
        self.client.post("/api/auth/register", json=self.test_user)
        response = self.client.post("/api/auth/register", json=self.test_user)
        
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["detail"], "Email is already registered")

    def test_register_user_invalid_payload(self):
        incomplete_user = {"full_name": "Bob", "email": "bob@example.com"}
        response = self.client.post("/api/auth/register", json=incomplete_user)
        
        self.assertEqual(response.status_code, 422)

    def test_login_success(self):
        self.client.post("/api/auth/register", json=self.test_user)
        
        login_payload = {
            "email": "alice@example.com",
            "password": "SecurePassword123!"
        }
        response = self.client.post("/api/auth/login", json=login_payload)
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("access_token", data)
        self.assertEqual(data["token_type"], "bearer")

    def test_login_invalid_credentials(self):
        self.client.post("/api/auth/register", json=self.test_user)
        
        invalid_payload = {
            "email": "alice@example.com",
            "password": "WrongPassword!"
        }
        response = self.client.post("/api/auth/login", json=invalid_payload)
        
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["detail"], "Invalid email or password")

    def test_get_me_success(self):
        # 1. Register & Login to get token
        self.client.post("/api/auth/register", json=self.test_user)
        login_res = self.client.post("/api/auth/login", json={
            "email": "alice@example.com",
            "password": "SecurePassword123!"
        })
        token = login_res.json()["access_token"]
        
        # 2. Call /api/auth/me with Authorization header
        headers = {"Authorization": f"Bearer {token}"}
        response = self.client.get("/api/auth/me", headers=headers)
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["email"], "alice@example.com")
        self.assertEqual(data["full_name"], "Alice Smith")
        self.assertEqual(data["role"], "user")

    def test_get_me_unauthorized(self):
        # Call /api/auth/me without an Authorization header
        response = self.client.get("/api/auth/me")
        self.assertEqual(response.status_code, 401)
