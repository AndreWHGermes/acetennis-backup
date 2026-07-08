#!/opt/hermes/.venv/bin/python3
"""Watchdog: check FitClub CRM server on port 8110, restart if down"""
import os, sys, time, urllib.request, subprocess

SERVER_DIR = "/opt/data/builder"
SERVER_SCRIPT = "/opt/data/builder/server.py"
PYTHON = "/opt/hermes/.venv/bin/python3"
PID_FILE = "/opt/data/builder/server.pid"

def is_alive():
    """Check if server responds on health endpoint"""
    try:
        r = urllib.request.urlopen("http://localhost:8110/api/v1/health", timeout=3)
        return r.status == 200
    except:
        return False

def start_server():
    """Start server and save PID"""
    proc = subprocess.Popen(
        [PYTHON, SERVER_SCRIPT],
        cwd=SERVER_DIR,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        preexec_fn=os.setsid,
    )
    with open(PID_FILE, "w") as f:
        f.write(str(proc.pid))
    time.sleep(2)
    if is_alive():
        print(f"Server started (PID {proc.pid})")
    else:
        print(f"Server started but not responding (PID {proc.pid})")

if __name__ == "__main__":
    if not is_alive():
        # Kill any stale processes on port
        try:
            import socket
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind(('', 8110))
            s.close()
        except:
            pass
        start_server()
    else:
        print("Server is alive")
