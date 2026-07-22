"""
Scam Intelligence Service Manual Test Script
Tests all endpoints: /health, /schema, /text, /url, /conversation, /risk
Audio is skipped (requires real .wav file).
"""
import urllib.request
import urllib.error
import json

SCAM_URL = "http://localhost:8001"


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
            return e.code, {"raw": e.read().decode() if hasattr(e, 'read') else str(e)}
    except Exception as e:
        return 0, {"error": str(e)}


def http_post_params(url, params):
    """POST with query parameters (for /url endpoint)."""
    from urllib.parse import urlencode
    full_url = f"{url}?{urlencode(params)}"
    req = urllib.request.Request(full_url, data=b"", method="POST")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode())
        except Exception:
            return e.code, {}
    except Exception as e:
        return 0, {"error": str(e)}


def test_scam_intelligence():
    print("=" * 65)
    print("  SCAM INTELLIGENCE SERVICE MANUAL TEST (PORT 8001)  ")
    print("=" * 65)

    # 1. Health check
    status, res = http_get(f"{SCAM_URL}/health")
    print(f"\n[1] GET /health -> {status}: {res}")
    assert status == 200, f"FAIL: health returned {status}"

    # 2. Schema
    status, res = http_get(f"{SCAM_URL}/schema")
    print(f"[2] GET /schema -> {status}: {res}")

    # 3. Text - Digital arrest scam message
    print(f"\n[3] POST /text - Digital Arrest scam message...")
    payload = {
        "text": (
            "This is CBI officer. Your Aadhaar number is linked to illegal transactions. "
            "You are under digital arrest. Do not talk to anyone. Send Rs. 50000 to UPI 9876543210@paytm "
            "to avoid immediate arrest. This is urgent. Do not hang up."
        )
    }
    status, res = http_post_json(f"{SCAM_URL}/text", payload)
    print(f"  Status {status}:")
    print(f"  risk_level: {res.get('risk_level')}")
    print(f"  overall_risk_score: {res.get('overall_risk_score')}")
    print(f"  digital_arrest_score: {res.get('digital_arrest_score')}")
    print(f"  scam_indicators: {len(res.get('scam_indicators', []))} found")
    print(f"  identifiers: {res.get('identifiers')}")
    print(f"  explanation: {res.get('explanation', '')[:150]}...")

    # 4. Text - Benign message (should score LOW)
    print(f"\n[4] POST /text - Benign message (should be LOW risk)...")
    payload = {"text": "Hi, your order has been delivered. Please rate us. Thank you for shopping!"}
    status, res = http_post_json(f"{SCAM_URL}/text", payload)
    print(f"  Status {status}: risk_level={res.get('risk_level')}, score={res.get('overall_risk_score')}")

    # 5. URL analysis - known safe URL
    print(f"\n[5] POST /url - Legitimate URL test...")
    status, res = http_post_params(f"{SCAM_URL}/url", {"url": "https://google.com"})
    print(f"  Status {status}: risk_level={res.get('risk_level')}, overall_risk={res.get('overall_risk_score')}, reasons={res.get('reasons')}")

    # 6. URL analysis - suspicious URL
    print(f"\n[6] POST /url - Suspicious phishing-like URL...")
    status, res = http_post_params(f"{SCAM_URL}/url", {"url": "http://sbi-login-secure-update.xyz/verify"})
    print(f"  Status {status}: risk_level={res.get('risk_level')}, overall_risk={res.get('overall_risk_score')}, reasons={res.get('reasons')}")

    # 7. Conversation analysis
    print(f"\n[7] POST /conversation - Multi-turn digital arrest scenario...")
    payload = {
        "turns": [
            {"speaker": "caller", "text": "Namaskar, main CBI headquarters se bol raha hoon. Aapka Aadhaar suspicious hai."},
            {"speaker": "victim", "text": "Ji, kya hua? Main kuch galat nahi kiya."},
            {"speaker": "caller", "text": "Aapko digital arrest kar liya gaya hai. Kisi ko mat batao. Abhi 1 lakh send karo NEFT se."},
            {"speaker": "victim", "text": "Please mujhe chhod do, main garib hoon."},
            {"speaker": "caller", "text": "Agar 30 minutes mein transfer nahi kiya toh police aayegi aur sab kuch seize kar lenge."},
        ]
    }
    status, res = http_post_json(f"{SCAM_URL}/conversation", payload)
    print(f"  Status {status}:")
    print(f"  overall_risk_score: {res.get('overall_risk_score')}")
    print(f"  risk_level: {res.get('risk_level')}")
    print(f"  digital_arrest_pattern_detected: {res.get('digital_arrest_pattern_detected')}")
    print(f"  escalation_trend: {res.get('escalation_trend')}")
    print(f"  per_turn_scores: {res.get('per_turn_scam_scores')}")
    print(f"  citizen_recommendation: {res.get('citizen_recommendation', '')[:120]}...")

    # 8. Risk fusion
    print(f"\n[8] POST /risk - Multi-source risk fusion...")
    payload = {"text_score": 0.85, "url_score": 0.7, "vision_score": 0.3, "historical_case_count": 5}
    status, res = http_post_json(f"{SCAM_URL}/risk", payload)
    print(f"  Status {status}: fused_score={res.get('fused_score')}, risk_level={res.get('risk_level')}")
    print(f"  contributing_factors: {res.get('contributing_factors')}")

    # 9. Empty text validation
    print(f"\n[9] POST /text - Empty text (should return 400)...")
    status, res = http_post_json(f"{SCAM_URL}/text", {"text": "   "})
    print(f"  Status {status}: {res.get('detail', res)}")
    assert status == 400, f"Expected 400, got {status}"

    print("\n" + "=" * 65)
    print("  SCAM INTELLIGENCE TEST COMPLETE  ")
    print("=" * 65)


if __name__ == "__main__":
    test_scam_intelligence()
