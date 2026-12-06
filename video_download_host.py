#!/usr/bin/env python3
"""Native messaging host for the Right-click Video Download extension.

The browser sends {"url": ..., "cookies": [...]} (its own cookies for that URL). This writes
them to a private cookies.txt and starts the download as a transient systemd user unit, so it
keeps going if the browser closes. The unit runs this file again with --run, which calls
yt-dlp, deletes the cookie file and posts a notification.
Logs: journalctl --user -u 'video-download-*'
"""
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile

HOME = os.path.expanduser("~")
# Browsers and systemd start this with their own PATH, which may miss the per-user installs
# of yt-dlp (pipx, pip --user) and of deno (its installer), the runtime yt-dlp needs for YouTube.
os.environ["PATH"] = f"{os.environ.get('PATH', '')}:{HOME}/.local/bin:{HOME}/.deno/bin"
YTDLP = shutil.which("yt-dlp") or "yt-dlp"


def videos_dir():
    try:
        out = subprocess.run(["xdg-user-dir", "VIDEOS"], capture_output=True, text=True).stdout.strip()
    except OSError:
        out = ""
    return out if out and out != HOME else os.path.join(HOME, "Videos")


def cookie_file(cookies):
    """Netscape cookies.txt, readable only by you (mkstemp creates it 0600)."""
    fd, path = tempfile.mkstemp(prefix="video-download-cookies-", suffix=".txt")
    with os.fdopen(fd, "w") as f:
        f.write("# Netscape HTTP Cookie File\n")
        for c in cookies:
            f.write("\t".join([
                c["domain"], "FALSE" if c.get("hostOnly") else "TRUE", c.get("path", "/"),
                "TRUE" if c.get("secure") else "FALSE", str(int(c.get("expirationDate", 0))),
                c["name"], c["value"],
            ]) + "\n")
    return path


def notify(summary, body=""):
    subprocess.run(["notify-send", "-a", "Video download", summary, body], check=False)


def run(url, cookies):
    notify("Downloading", url)
    output = os.path.join(videos_dir(), "%(title).150B [%(id)s].%(ext)s")
    p = subprocess.run([YTDLP, "--cookies", cookies, "--no-playlist", "-o", output,
                        "--print", "after_move:filepath", url], capture_output=True, text=True)
    os.unlink(cookies)
    sys.stderr.write(p.stderr)
    if p.returncode == 0:
        notify("Downloaded", os.path.basename(p.stdout.strip().splitlines()[-1]))
    else:
        errors = [line for line in p.stderr.splitlines() if line.startswith("ERROR")]
        notify("Download failed", (errors or ["see journalctl --user -u 'video-download-*'"])[-1][:300])
    # The notification is the report; a video that will not download is not a failed service
    # (exiting 1 would also set off failed-unit monitors). yt-dlp's errors are in the journal.
    return 0


def main():
    raw = sys.stdin.buffer.read(4)
    msg = json.loads(sys.stdin.buffer.read(struct.unpack("@I", raw)[0]))
    url = msg.get("url", "")
    if url.startswith(("http://", "https://")):
        cookies = cookie_file(msg.get("cookies", []))
        started = subprocess.run(["systemd-run", "--user", "--collect", "--quiet", "--unit",
                                  f"video-download-{os.getpid()}", sys.executable, __file__, "--run", url, cookies])
        reply = {"ok": started.returncode == 0}
    else:
        reply = {"ok": False, "error": f"not an http(s) URL: {url[:100]}"}
    data = json.dumps(reply).encode()
    sys.stdout.buffer.write(struct.pack("@I", len(data)) + data)
    sys.stdout.buffer.flush()


if __name__ == "__main__":
    sys.exit(run(sys.argv[2], sys.argv[3]) if sys.argv[1:2] == ["--run"] else main())
