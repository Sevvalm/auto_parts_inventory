import subprocess
import sys
import time
import urllib.request


def wait_for_backend(url: str, timeout: int = 15) -> bool:
    start = time.time()
    while time.time() - start < timeout:
        try:
            with urllib.request.urlopen(url) as response:
                if response.status == 200:
                    return True
        except Exception:
            time.sleep(0.5)
    return False


def main() -> None:
    print("Starting backend service (FastAPI)...")
    backend_proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "backend.app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            "8000",
        ]
    )

    if wait_for_backend("http://127.0.0.1:8000/health"):
        print("Backend is ready. Starting frontend service (Streamlit)...")
    else:
        print("Backend health check timed out. Starting frontend anyway...")

    frontend_proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            "frontend/app.py",
        ]
    )

    try:
        backend_proc.wait()
        frontend_proc.wait()
    except KeyboardInterrupt:
        print("\nShutting down services...")
        frontend_proc.terminate()
        backend_proc.terminate()
        frontend_proc.wait()
        backend_proc.wait()
        print("Shutdown complete.")


if __name__ == "__main__":
    main()