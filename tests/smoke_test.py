#!/usr/bin/env python3
"""Smoke test: start mtprotoproxy on 127.0.0.1:<free port>, wait for LISTEN, check tg:// links."""
import argparse
import os
import socket
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEST_SECRET = "0123456789abcdef0123456789abcdef"


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exe", default=None)
    args = ap.parse_args()

    port = free_port()
    cfg = os.path.join(tempfile.gettempdir(), "mtproxy_smoke_%d.py" % os.getpid())
    with open(cfg, "w", encoding="utf-8") as f:
        f.write(
            "PORT = %d\n"
            "USERS = {'smoke': '%s'}\n"
            "MODES = {'classic': True, 'secure': True, 'tls': True}\n"
            "TLS_DOMAIN = 'www.cloudflare.com'\n"
            "LISTEN_ADDR_IPV4 = '127.0.0.1'\n"
            "LISTEN_ADDR_IPV6 = ''\n" % (port, TEST_SECRET)
        )

    if args.exe:
        cmd = [args.exe, cfg]
    else:
        cmd = [sys.executable, os.path.join(ROOT, "mtprotoproxy.py"), cfg]

    proc = subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True,
                            encoding="utf-8", errors="replace")
    ok = False
    out = ""
    try:
        deadline = time.time() + 60
        while time.time() < deadline:
            if proc.poll() is not None:
                break
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=1):
                    ok = True
                    break
            except OSError:
                time.sleep(0.3)
        time.sleep(0.5)
        proc.terminate()
        try:
            out, _ = proc.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            out, _ = proc.communicate()
    finally:
        if proc.poll() is None:
            proc.kill()

    out = out or ""
    print(out[:4000])
    if not ok:
        print("SMOKE FAIL: port %d never listened" % port)
        sys.exit(1)
    needles = [
        "tg://proxy?",
        "secret=" + TEST_SECRET,
        "secret=dd" + TEST_SECRET,
        "secret=ee" + TEST_SECRET,
    ]
    for n in needles:
        if n not in out:
            print("SMOKE FAIL: missing %r in output" % n)
            sys.exit(1)
    print("SMOKE OK port=%d" % port)
    try:
        os.remove(cfg)
    except OSError:
        pass


if __name__ == "__main__":
    main()
