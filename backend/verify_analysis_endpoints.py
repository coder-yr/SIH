"""Quick check for risk, compliance, report endpoints"""
import json
import requests

BASE = "http://127.0.0.1:8000/api/v1"
HEADERS = {"Content-Type": "application/json"}

def check(path, payload):
    print(f"\n### {path}")
    resp = requests.post(f"{BASE}/{path}", json=payload, headers=HEADERS)
    print("Status:", resp.status_code)
    try:
        data = resp.json()
        print(json.dumps(data, indent=2)[:500])
    except Exception as exc:
        print("Response text:", resp.text[:500])
        print("Failed to decode JSON:", exc)

if __name__ == "__main__":
    payload = {"document_id": "dummy", "data": {}}
    for endpoint in ("risk", "compliance", "reports"):
        check(endpoint, payload)
