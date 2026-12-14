#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Routing regression test for rules/v2rayn.json.

Starts a local Xray-core (SOCKS inbound, proxy=blackhole / direct=freedom /
block=blackhole), sends one connection per target, reads the outbound tag from
the access log and compares it with the expected outbound.

Usage:
    python scripts/verify_routing.py --xray /path/to/xray --assets /dir/with/geosite.dat
    XRAY_BIN=... XRAY_LOCATION_ASSET=... python scripts/verify_routing.py

Exit code 0 = all targets match, 1 = at least one mismatch.
"""
import argparse
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = ROOT / "rules" / "v2rayn.json"

# (target, expected outbound). Domains are sent as-is (domainStrategy AsIs).
TARGETS = [
    # --- proxy (unmatched -> default outbound proxy, or explicit proxy rule) ---
    ("google.com", "proxy"),
    ("google.cn", "proxy"),
    ("googleapis.cn", "proxy"),
    ("services.googleapis.cn", "proxy"),
    ("gstatic.com", "proxy"),
    ("dl.google.com", "proxy"),
    ("youtube.com", "proxy"),
    ("youtu.be", "proxy"),
    ("chatgpt.com", "proxy"),
    ("claude.ai", "proxy"),
    ("github.com", "proxy"),
    ("githubusercontent.com", "proxy"),
    ("ghcr.io", "proxy"),
    ("npmjs.org", "proxy"),
    ("nuget.org", "proxy"),
    ("ippure.com", "proxy"),
    ("fast.com", "proxy"),
    ("twitter.com", "proxy"),
    ("facebook.com", "proxy"),
    ("bing.com", "proxy"),
    ("office.com", "proxy"),
    ("azure.com", "proxy"),
    ("portal.azure.com", "proxy"),
    ("visualstudio.com", "proxy"),
    ("teams.microsoft.com", "proxy"),
    ("outlook.com", "proxy"),
    ("onedrive.com", "proxy"),
    ("apple.com", "proxy"),
    ("icloud.com", "proxy"),
    # --- direct: Microsoft Store / login / account ---
    ("storeedgefd.dsx.mp.microsoft.com", "direct"),
    ("displaycatalog.mp.microsoft.com", "direct"),
    ("purchase.mp.microsoft.com", "direct"),
    ("licensing.mp.microsoft.com", "direct"),
    ("api.store.microsoft.com", "direct"),
    ("store.rl.mp.microsoft.com", "direct"),
    ("store-images.s-microsoft.com", "direct"),
    ("storecatalogrevocation.storequality.microsoft.com", "direct"),
    ("storecatalogrevocation.blob.core.windows.net", "direct"),
    ("img-prod-cms-rt-microsoft-com.akamaized.net", "direct"),
    ("cdn.content.prod.cms.rt.microsoft.com", "direct"),
    ("assets.windowsphone.com", "direct"),
    ("tlu.dl.delivery.mp.microsoft.com", "direct"),
    ("dl.delivery.mp.microsoft.com", "direct"),
    ("fe3.delivery.mp.microsoft.com", "direct"),
    ("fe3cr.delivery.mp.microsoft.com", "direct"),
    ("delivery.mp.microsoft.com", "direct"),
    ("dsp.mp.microsoft.com", "direct"),
    ("login.live.com", "direct"),
    ("login.microsoftonline.com", "direct"),
    ("login.microsoft.com", "direct"),
    ("login.windows.net", "direct"),
    ("account.live.com", "direct"),
    ("account.microsoft.com", "direct"),
    ("aadcdn.msftauth.net", "direct"),
    ("amcdn.msftauth.net", "direct"),
    # --- direct: CRL / OCSP ---
    ("digicert.com", "direct"),
    ("entrust.net", "direct"),
    ("sectigo.com", "direct"),
    ("usertrust.com", "direct"),
    ("globalsign.com", "direct"),
    ("comodoca.com", "direct"),
    ("letsencrypt.org", "direct"),
    # --- direct: AMD developer sites ---
    ("academy.amd.com", "direct"),
    ("academia.amd.com", "direct"),
    ("amd.com", "proxy"),
    # --- direct: mainland China ---
    ("baidu.com", "direct"),
    ("pan.baidu.com", "direct"),
    ("baidupcs.com", "direct"),
    ("baidubce.com", "direct"),
    ("bcebos.com", "direct"),
    ("bdstatic.com", "direct"),
    ("baiducontent.com", "direct"),
    ("qq.com", "direct"),
    # --- direct: private / LAN domains ---
    ("localhost", "direct"),
    ("router.asus.com", "direct"),
    # --- IP targets ---
    ("10.0.0.1", "direct"),
    ("172.16.0.1", "direct"),
    ("192.168.1.1", "direct"),
    ("127.0.0.1", "direct"),
    ("100.64.1.1", "direct"),
    ("169.254.1.1", "direct"),
    ("223.5.5.5", "direct"),
    ("114.114.114.114", "direct"),
    ("8.8.8.8", "proxy"),
]

LOG_RE = re.compile(r"accepted (?:tcp|udp):(.+?):(\d+) \[(\S+) (?:->|>>) (\w+)\]")


def load_rules(path):
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    rules = []
    for r in raw:
        if not r.get("enabled", True):
            continue
        x = {}
        for k in ("domain", "ip", "port", "network", "protocol"):
            if r.get(k):
                x[k] = r[k]
        x["outboundTag"] = r["outboundTag"]
        rules.append(x)
    return rules


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def socks_probe(port, target, dest_port=443):
    s = socket.create_connection(("127.0.0.1", port), timeout=5)
    try:
        s.sendall(b"\x05\x01\x00")
        if s.recv(2) != b"\x05\x00":
            return
        try:
            ip = socket.inet_aton(target)
            addr = b"\x01" + ip
        except OSError:
            hb = target.encode()
            addr = b"\x03" + bytes([len(hb)]) + hb
        s.sendall(b"\x05\x01\x00" + addr + struct.pack(">H", dest_port))
        s.settimeout(1.5)
        try:
            s.recv(10)
        except OSError:
            pass
    finally:
        s.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--xray", default=os.environ.get("XRAY_BIN", "xray"))
    ap.add_argument("--assets", default=os.environ.get("XRAY_LOCATION_ASSET", ""))
    ap.add_argument("--rules", default=str(RULES))
    ap.add_argument("--wait", type=float, default=8.0)
    args = ap.parse_args()

    rules = load_rules(args.rules)
    port = free_port()
    tmp = tempfile.mkdtemp(prefix="verify_routing_")
    log_file = Path(tmp) / "access.log"
    err_file = Path(tmp) / "error.log"
    cfg_file = Path(tmp) / "config.json"
    cfg = {
        "log": {"loglevel": "warning", "access": str(log_file), "error": str(err_file)},
        "inbounds": [{"tag": "socks-in", "listen": "127.0.0.1", "port": port,
                      "protocol": "socks", "settings": {"udp": False}}],
        "outbounds": [
            {"tag": "proxy", "protocol": "blackhole", "settings": {}},
            {"tag": "direct", "protocol": "freedom", "settings": {}},
            {"tag": "block", "protocol": "blackhole", "settings": {}},
        ],
        "routing": {"domainStrategy": "AsIs", "rules": rules},
    }
    cfg_file.write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    env = dict(os.environ)
    if args.assets:
        env["XRAY_LOCATION_ASSET"] = args.assets

    proc = subprocess.Popen([args.xray, "run", "-c", str(cfg_file)], cwd=tmp, env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ok = False
    try:
        deadline = time.time() + args.wait
        while time.time() < deadline:
            if proc.poll() is not None:
                break
            try:
                s = socket.create_connection(("127.0.0.1", port), timeout=0.5)
                s.close()
                ok = True
                break
            except OSError:
                time.sleep(0.1)
        if not ok:
            sys.stderr.write("xray did not start (check --xray / --assets and error log)\n")
            if err_file.exists():
                sys.stderr.write(err_file.read_text(encoding="utf-8", errors="replace"))
            return 2
        for target, _ in TARGETS:
            socks_probe(port, target)
            time.sleep(0.08)
        time.sleep(0.6)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        text = log_file.read_text(encoding="utf-8", errors="replace") if log_file.exists() else ""
        shutil.rmtree(tmp, ignore_errors=True)

    tags = {}
    for line in text.splitlines():
        m = LOG_RE.search(line)
        if m:
            tags[m.group(1)] = m.group(4)

    failed = 0
    for target, expected in TARGETS:
        got = tags.get(target)
        status = "OK" if got == expected else "FAIL"
        if status == "FAIL":
            failed += 1
        print("%-4s %-52s expect=%-6s got=%s" % (status, target, expected, got))
    print("rules=%d targets=%d failed=%d" % (len(rules), len(TARGETS), failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
