"""
VeriSight AI v2.2 - Unified One-Click Launcher & Public HTTPS Tunnel
-------------------------------------------------------------------
1. Starts the FastAPI neural engine on port 8000 (serving both API & Clean Box UI).
2. Spawns Cloudflare Tunnel to provide a 100% valid public HTTPS link with zero browser warnings.
3. Automatically opens http://localhost:8000 on your laptop.
"""
import sys
import os
import re
import time
import subprocess
import threading
import webbrowser
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
CLOUDFLARED_BIN = PROJECT_ROOT / "runtime" / "bin" / "cloudflared.exe"
URL_LOG_FILE = PROJECT_ROOT / "PUBLIC_DEMO_URL.txt"

def monitor_cloudflare_tunnel(proc):
    """Parses cloudflared stderr to extract the public trycloudflare.com URL."""
    url_found = None
    for line in iter(proc.stderr.readline, ''):
        if not line:
            break
        match = re.search(r'https://[a-zA-Z0-9\-]+\.trycloudflare\.com', line)
        if match and not url_found:
            url_found = match.group(0)
            print("\n" + "=" * 72)
            print("  🌐 PUBLIC HTTPS DEMO LINK (Share with anyone on any device):")
            print(f"  👉  {url_found}")
            print("=" * 72 + "\n")
            try:
                URL_LOG_FILE.write_text(url_found, encoding="utf-8")
            except Exception:
                pass

def open_local_browser():
    """Opens http://localhost:8000 cleanly in the default browser."""
    time.sleep(2.5)
    print(" [*] Opening local dashboard: http://localhost:8000")
    webbrowser.open("http://localhost:8000")

def main():
    print("=" * 72)
    print("     VERISIGHT AI v2.2 - NEURAL DEEPFAKE FORENSIC STUDIO")
    print("=" * 72)
    print(" [*] Local Environment: http://localhost:8000")
    print(" [*] Security State: Chromium Trusted Secure Context (ZERO red warnings)")
    print(" [*] Forensic Models: EfficientNet-B0 + 2D FFT + Log-Mel CNN + Wav2Vec2 + BiLSTM")
    print("=" * 72)

    # 1. Start Cloudflare Tunnel if binary exists
    tunnel_proc = None
    if CLOUDFLARED_BIN.is_file():
        print(" [*] Establishing public HTTPS tunnel via Cloudflare...")
        try:
            tunnel_proc = subprocess.Popen(
                [str(CLOUDFLARED_BIN), "tunnel", "--url", "http://127.0.0.1:8000"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1
            )
            threading.Thread(target=monitor_cloudflare_tunnel, args=(tunnel_proc,), daemon=True).start()
        except Exception as e:
            print(f" [!] Could not start tunnel: {e}")
    else:
        print(" [!] Cloudflare binary not found at runtime/bin/cloudflared.exe (Local only mode)")

    # 2. Trigger auto-browser open
    threading.Thread(target=open_local_browser, daemon=True).start()

    # 3. Run FastAPI backend (which serves dist/index.html & assets)
    python_exe = sys.executable
    cmd = [
        python_exe, "-m", "uvicorn",
        "backend.app.main:app",
        "--host", "127.0.0.1",
        "--port", "8000"
    ]
    try:
        subprocess.run(cmd, cwd=str(PROJECT_ROOT))
    except KeyboardInterrupt:
        print("\n[*] Stopping VeriSight AI...")
    finally:
        if tunnel_proc:
            tunnel_proc.terminate()

if __name__ == "__main__":
    main()
