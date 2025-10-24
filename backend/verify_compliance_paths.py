"""
Verify both /api/v1/compliance and /api/v1/compliance/ accept POST without redirect
and return a non-500 response. Also print CORS headers from OPTIONS.
"""
import requests

BASE = "http://127.0.0.1:8000/api/v1/compliance"
OPTIONS_HEADERS = {
    "Origin": "http://localhost:3000",
    "Access-Control-Request-Method": "POST",
    "Access-Control-Request-Headers": "Authorization, Content-Type"
}
POST_HEADERS = {
    "Origin": "http://localhost:3000",
    "Content-Type": "application/json",
}

payload = {"document_id": "dummy", "data": {}}

for path in (BASE, BASE + "/"):
    print(f"\n=== Testing {path} ===")
    r = requests.options(path, headers=OPTIONS_HEADERS)
    cors = {k: v for k, v in r.headers.items() if k.lower().startswith("access-control")}
    print("OPTIONS:", r.status_code, cors)
    r = requests.post(path, json=payload, headers=POST_HEADERS)
    print("POST:", r.status_code, r.text[:300])
