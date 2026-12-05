#!/usr/bin/env python3
"""Checks the parts of video_download_host.py that need no browser, network or systemd:
the cookies.txt it writes loads as a Netscape cookie file, and the native messaging framing
round-trips (a non-http URL is refused before anything is started). Run: python3 test_host.py
"""
import http.cookiejar
import json
import os
import stat
import struct
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video_download_host as host  # noqa: E402

# Cookies as the extension sends them (cookies.getAll): a domain cookie and a host-only session cookie.
path = host.cookie_file([
    {"domain": ".example.com", "hostOnly": False, "path": "/", "secure": True,
     "expirationDate": 1893456000.5, "name": "SID", "value": "abc"},
    {"domain": "www.example.com", "hostOnly": True, "path": "/", "secure": False, "name": "s", "value": "1"},
])
try:
    assert stat.S_IMODE(os.stat(path).st_mode) == 0o600, "cookie file must be private"
    jar = http.cookiejar.MozillaCookieJar()
    jar.load(path, ignore_discard=True, ignore_expires=True)
    got = {(c.domain, c.name, c.value, c.secure, c.domain_initial_dot) for c in jar}
    assert got == {(".example.com", "SID", "abc", True, True), ("www.example.com", "s", "1", False, False)}, got
finally:
    os.unlink(path)

msg = json.dumps({"url": "file:///etc/passwd", "cookies": []}).encode()
out = subprocess.run([sys.executable, host.__file__], input=struct.pack("@I", len(msg)) + msg,
                     capture_output=True, check=True).stdout
reply = json.loads(out[4:4 + struct.unpack("@I", out[:4])[0]])
assert reply["ok"] is False and "not an http(s) URL" in reply["error"], reply

print("ok")
