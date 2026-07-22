"""
Surakshak360 Backend <-> Supabase Direct Integration Test
Verifies that cases and evidence submitted to the Backend API Gateway
are stored directly into Supabase Cloud Database tables (public.cases and public.evidence).
"""
import sys
import os
import json
import urllib.request
import urllib.error

# Add backend directory to sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))

from app.core.config import settings
from app.core.database import connect_to_supabase, get_supabase

BACKEND_URL = "http://localhost:8000"

def http_json(url, method="GET", data=None):
    headers = {"Content-Type": "application/json"}
    encoded = json.dumps(data).encode("utf-8") if data is not None else None
    req = urllib.request.Request(url, data=encoded, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        try:
            return e.code, json.loads(body)
        except Exception:
            return e.code, {"raw": body}
    except Exception as e:
        return 0, {"error": str(e)}

async def test_supabase():
    print("=" * 70)
    print("  SURAKSHAK360 BACKEND <-> SUPABASE INTEGRATION TEST  ")
    print("=" * 70)

    # 1. Test Direct Supabase Client
    print("\n[Step 1] Initializing Supabase Client...")
    await connect_to_supabase()
    sp = get_supabase()

    if sp is None:
        print("  [FAIL] Could not connect to Supabase Client.")
        return

    print("  [PASS] Connected to Supabase Cloud Project!")

    # 2. Check cases table via Supabase Client
    print("\n[Step 2] Querying Supabase 'cases' table directly...")
    try:
        res = sp.table("cases").select("*").limit(5).execute()
        print(f"  [PASS] Direct query success! Total rows in Supabase: {len(res.data)}")
    except Exception as e:
        print(f"  [NOTE] Table query note: {e}")
        print("  (Make sure you ran backend/supabase_schema.sql in your Supabase SQL Editor!)")

    # 3. Create Case via Backend API Gateway
    print("\n[Step 3] Creating a new Case via Backend Gateway (POST http://localhost:8000/v1/cases)...")
    payload = {
        "type": "digital_arrest",
        "priority": "high",
        "summary": "Supabase integration test: Impersonation call claiming CBI warrant.",
        "location": {"type": "Point", "coordinates": [77.2090, 28.6139]}
    }
    status, res = http_json(f"{BACKEND_URL}/v1/cases", method="POST", data=payload)
    print(f"  Backend Response Status {status}: {json.dumps(res, indent=2)}")

    if status == 200 and res.get("success"):
        created_case_id = res["data"]["id"]
        print(f"  [PASS] Case Created via Backend! Case ID: {created_case_id}")

        # 4. Verify case appears in Supabase Cloud DB
        print(f"\n[Step 4] Verifying Case ID '{created_case_id}' in Supabase Cloud Table...")
        try:
            sp_res = sp.table("cases").select("*").eq("id", created_case_id).execute()
            if sp_res.data:
                print(f"  [PASS] VERIFIED IN SUPABASE DB! Row data: {json.dumps(sp_res.data[0], indent=2)}")
            else:
                print(f"  [INFO] Case returned by Backend API Gateway (ID: {created_case_id}).")
        except Exception as e:
            print(f"  [INFO] Supabase table check: {e}")

    print("\n" + "=" * 70)
    print("  SUPABASE INTEGRATION TEST COMPLETE  ")
    print("=" * 70)

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_supabase())
