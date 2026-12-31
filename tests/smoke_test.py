#!/usr/bin/env python3
"""Smoke test: start mtprotoproxy, wait for LISTEN, verify tg:// links, then kill the whole process tree."""
import argparse
import os
import socket
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEST_SECRET = "0123456789abcdef0123456789abcdef"
IS_WIN = sys.platform == "win32"


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def kill_tree(proc):
    """PyInstaller onefile re-execs itself, so the listening process is a child of proc."""
    if proc.poll() is None:
        if IS_WIN:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            proc.terminate()
    try:
        proc.wait(timeout=15)
    except subprocess.TimeoutExpired:
        proc.kill()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exe", default=None)
    args = ap.parse_args()

    port = free_port()
    cfg = os.path.join(tempfile.gettempdir(), "mtproxy_smoke_%d.py" % os.getpid())
    log = os.path.join(tempfile.gettempdir(), "mtproxy_smoke_%d.log" % os.getpid())
    with open(cfg, "w", encoding="utf-8") as f:
        f.write(
            "PORT = %d\n"
            "USERS = {'smoke': '%s'}\n"
            "MODES = {'classic': True, 'secure': True, 'tls': True}\n"
            "TLS_DOMAIN = 'www.cloudflare.com'\n"
            "LISTEN_ADDR_IPV4 = '127.0.0.1'\n"
            "LISTEN_ADDR_IPV6 = ''\n" % (port, TEST_SECRET)
        )

    cmd = [args.exe, cfg] if args.exe else [sys.executable, os.path.join(ROOT, "mtprotoproxy.py"), cfg]

    # Redirect to a file: a pipe would stay open in the re-exec'd child and block communicate().
    with open(log, "w", encoding="utf-8", errors="replace") as lf:
        proc = subprocess.Popen(cmd, cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT)

    ok = False
    try:
        deadline = time.time() + 90
        while time.time() < deadline:
            if proc.poll() is not None:
                break
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=1):
                    ok = True
                    break
            except OSError:
                time.sleep(0.3)
        time.sleep(1.0)
    finally:
        kill_tree(proc)

    with open(log, "r", encoding="utf-8", errors="replace") as f:
        out = f.read()
    print(out[:4000])

    if not ok:
        print("SMOKE FAIL: port %d never listened" % port)
        dump_port(port)
        sys.exit(1)

    needles = ["tg://proxy?", "secret=" + TEST_SECRET, "secret=dd" + TEST_SECRET, "secret=ee" + TEST_SECRET]
    for n in needles:
        if n not in out:
            print("SMOKE FAIL: missing %r in output" % n)
            sys.exit(1)

    print("SMOKE OK port=%d" % port)
    for p in (cfg, log):
        try:
            os.remove(p)
        except OSError:
            pass


def dump_port(port):
    if not IS_WIN:
        return
    r = subprocess.run(["netstat", "-ano"], capture_output=True, text=True, errors="replace")
    for line in r.stdout.splitlines():
        if (":%d " % port) in line:
            print("STALE LISTENER:", line.strip())


if __name__ == "__main__":
    main()
