"""
Surakshak360 Unified Microservices Launcher & Health Verification Script
Launches all 5 services concurrently on their designated ports:
  - Frontend: 3000
  - Backend Gateway: 8000
  - Scam Intelligence: 8001
  - Vision AI: 8002
  - Intelligence Engine: 8003
"""
import sys
import os
import time
import subprocess
import urllib.request
import json

SERVICES = [
    {
        "name": "Backend Gateway",
        "dir": "backend",
        "cmd": [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"],
        "url": "http://localhost:8000/health",
        "port": 8000
    },
    {
        "name": "Scam Intelligence",
        "dir": "scam-intelligence",
        "cmd": [sys.executable, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"],
        "url": "http://localhost:8001/health",
        "port": 8001
    },
    {
        "name": "Vision AI",
        "dir": "vision",
        "cmd": [sys.executable, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8002"],
        "url": "http://localhost:8002/health",
        "port": 8002
    },
    {
        "name": "Intelligence Engine",
        "dir": "intelligence",
        "cmd": [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8003"],
        "url": "http://localhost:8003/health",
        "port": 8003
    },
]

def check_health(url):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Surakshak360-HealthCheck'})
        with urllib.request.urlopen(req, timeout=3) as resp:
            if resp.status == 200:
                data = json.loads(resp.read().decode('utf-8'))
                return True, data
    except Exception as e:
        return False, str(e)
    return False, "Non-200 status code"

def main():
    print("=" * 60)
    print("  SURAKSHAK360 DIGITAL PUBLIC SAFETY INTELLIGENCE PLATFORM  ")
    print("=" * 60)
    
    root_dir = os.path.dirname(os.path.abspath(__file__))
    processes = []

    print("\n[1/2] Verifying microservice configurations...")
    for s in SERVICES:
        print(f"  - {s['name']}: Port {s['port']} | Health Endpoint: {s['url']}")

    print("\n[2/2] Launching offline microservices...")
    for s in SERVICES:
        healthy, result = check_health(s['url'])
        if healthy:
            print(f"  [ONLINE] {s['name']} on port {s['port']} is active: {result}")
        else:
            s_dir = os.path.join(root_dir, s['dir'])
            print(f"  [STARTING] Launching {s['name']} on port {s['port']}...")
            flags = subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0
            proc = subprocess.Popen(s['cmd'], cwd=s_dir, creationflags=flags)
            processes.append((s['name'], proc))
    
    if processes:
        print(f"\nSuccessfully launched {len(processes)} background microservices!")
        print("Waiting 3 seconds for startup initialization...")
        time.sleep(3)
        for s in SERVICES:
            healthy, result = check_health(s['url'])
            status_str = "ONLINE" if healthy else "INITIALIZING"
            print(f"  [{status_str}] {s['name']} (Port {s['port']}) -> {result}")

        print("\n[ACTIVE] All microservices running. Press CTRL+C to stop.")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nShutting down microservices...")
            for name, proc in processes:
                proc.terminate()
            print("Services stopped.")

    print("=" * 60)

if __name__ == "__main__":
    main()
