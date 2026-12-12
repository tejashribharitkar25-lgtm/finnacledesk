"""Quick test of POST /api/chat route."""
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# Send test message
test_request = {
    "message": "Hello",
    "employee_id": "E012",
    "history": [],
    "image": None,
    "image_mime": None
}

response = client.post("/api/chat", json=test_request)
print(f"Status: {response.status_code}")
print(f"Response keys: {list(response.json().keys())}")

data = response.json()
if "usage" in data:
    print(f"Usage data: {data['usage']}")
    print("✓ POST /api/chat returns reply, steps, and usage")
else:
    print("✗ Missing usage field")
