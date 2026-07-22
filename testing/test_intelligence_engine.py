"""
Intelligence Engine Manual Test Script (Port 8003)
Tests: /health, /fuse, /graph/query, /hotspots, /evidence/generate, /jobs/{id}
"""
import urllib.request
import urllib.error
import json

INTEL_URL = "http://localhost:8003"


def http_get(url):
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            return resp.status, json.loads(resp.read().decode())
    except Exception as e:
        return 0, {"error": str(e)}


def http_post_json(url, payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode())
        except Exception:
            return e.code, {"raw": str(e)}
    except Exception as e:
        return 0, {"error": str(e)}


def test_intelligence():
    print("=" * 65)
    print("  INTELLIGENCE ENGINE MANUAL TEST (PORT 8003)  ")
    print("=" * 65)

    # 1. Health check
    status, res = http_get(f"{INTEL_URL}/health")
    print(f"\n[1] GET /health -> {status}:")
    print(json.dumps(res, indent=2))
    assert status == 200, f"FAIL: health returned {status}"

    # 2. POST /fuse - Digital arrest case with scam + vision results
    print(f"\n[2] POST /fuse - Digital arrest case fusion...")
    fuse_payload = {
        "case_id": "test-case-digital-arrest-001",
        "scam_result": {
            "overall_risk_score": 0.87,
            "digital_arrest_score": 0.98,
            "phishing_score": 0.3,
            "urgency_score": 0.9,
            "isolation_score": 0.6,
            "risk_level": "HIGH",
            "scam_indicators": [
                {"category": "digital_arrest_impersonation", "matched_phrase": "CBI officer", "similarity_score": 0.94}
            ],
            "identifiers": {
                "phone_numbers": ["+919876543210"],
                "upi_ids": ["9876543210@paytm"],
                "urls": [],
                "email_addresses": [],
                "bank_account_like": []
            },
            "entities": [
                {"text": "CBI", "label": "ORG", "start_char": 8, "end_char": 11},
                {"text": "Aadhaar", "label": "PRODUCT", "start_char": 40, "end_char": 47}
            ]
        },
        "vision_result": {
            "overall_risk_score": 0.05,
            "risk_level": "LOW"
        },
        "user_report": {
            "reporter_id": "user-001",
            "priority": "high",
            "case_type": "digital_arrest",
            "location": {"lat": 28.6139, "lng": 77.2090}
        }
    }
    status, res = http_post_json(f"{INTEL_URL}/fuse", fuse_payload)
    print(f"  Status {status}:")
    if "result" in res:
        r = res["result"]
        print(f"  job_id: {res.get('job_id')}")
        print(f"  risk_level: {r.get('risk_level')}")
        print(f"  overall_score: {r.get('overall_score')}")
        print(f"  linked_cases: {r.get('linked_cases')}")
        print(f"  network_analysis: {r.get('network_analysis')}")
        print(f"  recommendations.citizen: {r.get('recommendations', {}).get('citizen', [])[:1]}")
        job_id = res.get("job_id")
    else:
        print(json.dumps(res, indent=2))
        job_id = None

    # 3. POST /fuse second time - for linking test
    print(f"\n[3] POST /fuse - Counterfeit currency case (for linking)...")
    fuse_payload2 = {
        "case_id": "test-case-counterfeit-002",
        "scam_result": {
            "overall_risk_score": 0.2,
            "digital_arrest_score": 0.0,
            "risk_level": "LOW",
            "identifiers": {"phone_numbers": ["+919876543210"], "upi_ids": [], "urls": [], "email_addresses": [], "bank_account_like": []},
            "entities": []
        },
        "vision_result": {
            "overall_risk_score": 0.72,
            "verdict": "LIKELY_COUNTERFEIT",
            "risk_level": "HIGH"
        },
        "user_report": {
            "case_type": "counterfeit",
            "priority": "high",
            "location": {"lat": 28.7041, "lng": 77.1025}
        }
    }
    status, res2 = http_post_json(f"{INTEL_URL}/fuse", fuse_payload2)
    print(f"  Status {status}: risk_level={res2.get('result', {}).get('risk_level')}, overall_score={res2.get('result', {}).get('overall_score')}")
    # Check if cases were linked (same phone number)
    linked = res2.get("result", {}).get("linked_cases", [])
    print(f"  linked_cases (should share phone +919876543210): {linked}")

    # 4. GET /graph/query - query the network for a phone number entity
    print(f"\n[4] POST /graph/query - Entity graph expansion...")
    status, res = http_post_json(f"{INTEL_URL}/graph/query", {
        "entity_type": "PhoneNumber",
        "entity_id": "+919876543210",
        "depth": 2
    })
    print(f"  Status {status}:")
    if status == 200:
        print(f"  nodes: {len(res.get('nodes', []))}, edges: {len(res.get('edges', []))}, clusters: {len(res.get('clusters', []))}")
    else:
        print(json.dumps(res, indent=2))

    # 5. GET /hotspots
    print(f"\n[5] GET /hotspots...")
    status, res = http_get(f"{INTEL_URL}/hotspots")
    print(f"  Status {status}:")
    if status == 200:
        print(f"  clusters: {len(res.get('clusters', []))}, heatmap_points: {len(res.get('heatmap_data', []))}")
        if res.get("clusters"):
            print(f"  first cluster: {res['clusters'][0]}")
    else:
        print(json.dumps(res, indent=2))

    # 6. GET /jobs/{id}
    if job_id:
        print(f"\n[6] GET /jobs/{job_id}...")
        status, res = http_get(f"{INTEL_URL}/jobs/{job_id}")
        print(f"  Status {status}: {res.get('status')}")

    # 7. POST /evidence/generate
    print(f"\n[7] POST /evidence/generate...")
    status, res = http_post_json(f"{INTEL_URL}/evidence/generate", {
        "case_id": "test-case-digital-arrest-001",
        "format": "json"
    })
    print(f"  Status {status}:")
    if status == 200:
        print(f"  json_url: {res.get('json_url')}")
        print(f"  timeline entries: {len(res.get('timeline', []))}")
        print(f"  appendices: {res.get('appendices')}")
    else:
        print(json.dumps(res, indent=2))

    # 8. Invalid fuse - blank case_id (should 422)
    print(f"\n[8] POST /fuse - blank case_id (should 422)...")
    status, res = http_post_json(f"{INTEL_URL}/fuse", {"case_id": "  "})
    print(f"  Status {status}: {res.get('detail', res)[:80] if isinstance(res.get('detail'), str) else res}")

    print("\n" + "=" * 65)
    print("  INTELLIGENCE ENGINE TEST COMPLETE  ")
    print("=" * 65)


if __name__ == "__main__":
    test_intelligence()
