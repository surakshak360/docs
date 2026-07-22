"""
Surakshak360 Port Reset & Cleanup Utility
Frees up ports 8000, 8001, 8002, 8003, and 3000 if they are occupied.
"""
import sys
import subprocess

PORTS = [8000, 8001, 8002, 8003, 3000]

def stop_services():
    print("=" * 60)
    print("  SURAKSHAK360 PORT RESET UTILITY  ")
    print("=" * 60)
    
    if sys.platform == "win32":
        for port in PORTS:
            try:
                cmd = f"powershell -Command \"Get-NetTCPConnection -LocalPort {port} -ErrorAction SilentlyContinue | ForEach-Object {{ Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }}\""
                subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                print(f"  [OK] Cleared port {port}")
            except Exception as e:
                print(f"  [INFO] Port {port}: {e}")
    else:
        for port in PORTS:
            try:
                subprocess.run(f"fuser -k {port}/tcp", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                print(f"  [OK] Cleared port {port}")
            except Exception as e:
                print(f"  [INFO] Port {port}: {e}")

    print("\nPorts cleared! You can now launch services cleanly via:")
    print("  python start-services.py")
    print("=" * 60)

if __name__ == "__main__":
    stop_services()
