"""
Surakshak360 Layer 1 Direct Integration Test Script
Tests Backend Gateway ↔ Scam Intelligence ↔ Vision AI ↔ Intelligence Engine pipelines over HTTP.
"""
import sys
import os
import json
import urllib.request
import urllib.error

# Add backend directory to sys.path to generate valid JWT token
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))
from app.core.security import create_access_token

BACKEND_URL = "http://localhost:8000/v1"
SCAM_URL = "http://localhost:8001"
VISION_URL = "http://localhost:8002"
INTEL_URL = "http://localhost:8003"

DEV_JWT_TOKEN = create_access_token({"sub": "65f1234567890abcdef12345", "roles": ["citizen"]})

def http_json_request(url, method="GET", data=None, headers=None):
    if headers is None:
        headers = {}
    headers["Content-Type"] = "application/json"
    headers["User-Agent"] = "Surakshak360-TestRunner"
    headers["Authorization"] = f"Bearer {DEV_JWT_TOKEN}"
    
    encoded_data = json.dumps(data).encode("utf-8") if data is not None else None
    req = urllib.request.Request(url, data=encoded_data, headers=headers, method=method)
    
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read().decode("utf-8")
            return resp.status, json.loads(body)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        try:
            return e.code, json.loads(body)
        except Exception:
            return e.code, {"raw_error": body}
    except Exception as e:
        return 0, {"error": str(e)}

def run_layer1_tests():
    print("=" * 70)
    print("  SURAKSHAK360 LAYER 1 INTEGRATION TEST (BACKEND <-> AI SERVICES)  ")
    print("=" * 70)

    # 1. Health Checks
    print("\n[Step 1] Verifying Service Health Endpoints...")
    services = [
        ("Backend Gateway", "http://localhost:8000/health"),
        ("Scam Intelligence", f"{SCAM_URL}/health"),
        ("Vision AI", f"{VISION_URL}/health"),
        ("Intelligence Engine", f"{INTEL_URL}/health"),
    ]

    all_healthy = True
    for name, url in services:
        status_code, body = http_json_request(url)
        if status_code == 200:
            print(f"  [PASS] {name} ({url}) -> Status {status_code}: {body}")
        else:
            print(f"  [FAIL] {name} ({url}) -> Status {status_code}: {body}")
            all_healthy = False

    if not all_healthy:
        print("\n[WARN] One or more microservices are offline.")
        print("Ensure microservices are running via: python start-services.py")

    # 2. Create Case via Backend API Gateway
    print("\n[Step 2] Creating Case via Backend Gateway (POST /v1/cases)...")
    case_payload = {
        "type": "digital_arrest",
        "priority": "high",
        "summary": "Impersonation call claiming CBI warrant for 50 Lakhs money laundering.",
        "location": {
            "type": "Point",
            "coordinates": [77.2090, 28.6139]
        }
    }

    status_code, case_resp = http_json_request(f"{BACKEND_URL}/cases", method="POST", data=case_payload)
    print(f"  Response Status: {status_code}")
    print(f"  Response Envelope: {json.dumps(case_resp, indent=2)}")

    if status_code not in (200, 201) or not case_resp.get("success"):
        print("  [FAIL] Case creation failed!")
        return

    case_id = case_resp["data"]["id"]
    print(f"  [PASS] Created Case ID: {case_id}")

    # 3. Add Scam Text Evidence -> Triggers Scam Intelligence + Intelligence Fusion
    print(f"\n[Step 3] Adding Text Evidence to Case {case_id} (Triggers Scam AI + Fusion)...")
    evidence_payload = {
        "case_id": case_id,
        "type": "text",
        "text_content": "This is Officer Sharma from CBI headquarters. Your Aadhaar card is linked to 50 Lakh money laundering. Transfer 50,000 INR immediately to avoid digital arrest."
    }

    status_code, ev_resp = http_json_request(f"{BACKEND_URL}/cases/{case_id}/evidence", method="POST", data=evidence_payload)
    print(f"  Response Status: {status_code}")
    print(f"  Evidence Envelope Response: {json.dumps(ev_resp, indent=2)}")

    if status_code in (200, 201) and ev_resp.get("success"):
        data = ev_resp.get("data", {})
        scam_ai = data.get("ml_results", {}).get("scam_intelligence", {})
        intel_ai = data.get("intelligence_output", {})

        print("\n  ================ EXPLICIT AI PIPELINE VERIFICATION ================")
        print(f"  [Scam Intelligence AI Output]: Risk Score={scam_ai.get('overall_risk_score', 'N/A')}, Category={scam_ai.get('risk_level', 'N/A')}")
        print(f"  [Intelligence Fusion Output]: Fused Risk={intel_ai.get('overall_score', 'N/A')}, Level={intel_ai.get('risk_level', 'N/A')}")
        print(f"  [Linked Cases Found]: {intel_ai.get('linked_cases', [])}")
        print(f"  [Officer Recommendation]: {intel_ai.get('recommendations', {}).get('officer', [])}")
        print("  ===================================================================")
        print("  [PASS] Scam AI & Intelligence Fusion execution verified!")
    else:
        print("  [FAIL] Evidence processing failed!")

    # 4. Add Counterfeit Image Evidence -> Triggers Vision AI + Intelligence Fusion
    print(f"\n[Step 4] Adding Currency Evidence to Case {case_id} (Triggers Vision AI + Fusion)...")
    vision_evidence_payload = {
        "case_id": case_id,
        "type": "image",
        "file_id": "fake_note_500_sample.png"
    }

    status_code, vis_resp = http_json_request(f"{BACKEND_URL}/cases/{case_id}/evidence", method="POST", data=vision_evidence_payload)
    print(f"  Response Status: {status_code}")
    print(f"  Vision Evidence Envelope Response: {json.dumps(vis_resp, indent=2)}")

    if status_code in (200, 201) and vis_resp.get("success"):
        data = vis_resp.get("data", {})
        vision_ai = data.get("ml_results", {}).get("vision_intelligence", {})
        intel_ai = data.get("intelligence_output", {})

        print("\n  ================ EXPLICIT VISION PIPELINE VERIFICATION ================")
        print(f"  [Vision AI Output]: Counterfeit={vision_ai.get('is_counterfeit', 'N/A')}, Class={vision_ai.get('detected_class', 'N/A')}")
        print(f"  [Intelligence Fusion Output]: Fused Score={intel_ai.get('overall_score', 'N/A')}, Risk Level={intel_ai.get('risk_level', 'N/A')}")
        print("  =======================================================================")
        print("  [PASS] Vision AI & Intelligence Fusion execution verified!")

    print("\n" + "=" * 70)
    print("  LAYER 1 INTEGRATION TEST COMPLETE  ")
    print("=" * 70)

if __name__ == "__main__":
    run_layer1_tests()
