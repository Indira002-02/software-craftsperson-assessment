import unittest
from starlette.testclient import TestClient
from app.main import app

class TestMain(unittest.TestCase):
    def setUp(self):
        # Create a test client that can send requests to our FastAPI app
        self.client = TestClient(app)

    def test_health_check(self):
        # Send a GET request to the /health endpoint
        response = self.client.get("/health")
        
        # Verify the HTTP status code is 200
        self.assertEqual(response.status_code, 200)
        
        # Verify the returned JSON matches expectations
        self.assertEqual(
            response.json(),
            {"status": "ok", "message": "Event Ticket Booking API is operational"}
        )

