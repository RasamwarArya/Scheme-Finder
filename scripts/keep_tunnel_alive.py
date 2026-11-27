"""Keep the public demo URL alive.

Starts a Cloudflare quick tunnel to the local API, writes the public URL to
LIVE_URL.txt, and restarts the tunnel if it ever drops. The quick-tunnel hostname
changes on every restart, so the file is rewritten each time.

Usage:  python scripts/keep_tunnel_alive.py [port]
"""
from __future__ import annotations

import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
URL_FILE = ROOT / "LIVE_URL.txt"
CLOUDFLARED_CANDIDATES = [
    r"C:\HERMES-BIZ\00-TOOLS\bin\cloudflared.exe",
    "cloudflared",
]
URL_RE = re.compile(r"https://[a-z0-9-]+\.trycloudflare\.com")


def find_cloudflared() -> str:
    for cand in CLOUDFLARED_CANDIDATES:
        if Path(cand).exists():
            return cand
    return "cloudflared"


def start_tunnel(binary: str):
    proc = subprocess.Popen(
        [binary, "tunnel", "--no-autoupdate", "--url", f"http://127.0.0.1:{PORT}"],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1,
        encoding="utf-8", errors="replace",
    )
    url = None
    deadline = time.time() + 60
    while time.time() < deadline and proc.poll() is None:
        line = proc.stdout.readline()
        if not line:
            continue
        m = URL_RE.search(line)
        if m:
            url = m.group(0)
            break
    return proc, url


def main() -> int:
    binary = find_cloudflared()
    print(f"[tunnel] binary: {binary}")
    print(f"[tunnel] target: http://127.0.0.1:{PORT}")
    restarts = 0
    while True:
        proc, url = start_tunnel(binary)
        if url:
            URL_FILE.write_text(url + "\n", encoding="utf-8")
            print(f"[tunnel] LIVE URL: {url}", flush=True)
            print(f"[tunnel] written to {URL_FILE}", flush=True)
        else:
            print("[tunnel] no URL in the first 60s of output", flush=True)
        # follow the tunnel until it exits
        try:
            for line in proc.stdout:
                if "Registered tunnel connection" in line:
                    print("[tunnel] connected", flush=True)
        except Exception:
            pass
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
        restarts += 1
        print(f"[tunnel] tunnel ended (restart #{restarts}); restarting in 5s", flush=True)
        time.sleep(5)


if __name__ == "__main__":
    raise SystemExit(main())
