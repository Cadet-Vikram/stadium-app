import subprocess
import os
import time
import sys

def start_backend():
    print("Starting Backend...")
    return subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"], cwd=os.path.join(os.getcwd(), "backend"))

def start_frontend():
    print("Starting Frontend...")
    return subprocess.Popen(["npm", "run", "dev"], cwd=os.path.join(os.getcwd(), "frontend", "stadium-app"), shell=True)

if __name__ == "__main__":
    backend_proc = start_backend()
    time.sleep(2)  # Give backend time to start
    frontend_proc = start_frontend()

    print("\nSmart Stadium System is running!")
    print("User App: http://localhost:5173")
    print("Admin Dashboard: http://localhost:5173/admin")
    print("Backend API: http://localhost:8000")
    print("\nPress Ctrl+C to stop both processes.")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping services...")
        backend_proc.terminate()
        frontend_proc.terminate()
