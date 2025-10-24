import requests

BASE = "http://127.0.0.1:8000/api/v1"
PAYLOAD = {
    "document_id": "dummy",
    "content": "This is a sample DPR text about cost, environmental impact, and compliance measures."
}

for endpoint in ("risk", "compliance", "reports"):
    response = requests.post(f"{BASE}/{endpoint}", json=PAYLOAD)
    print("\nEndpoint:", endpoint, "Status:", response.status_code)
    print(response.text[:500])
