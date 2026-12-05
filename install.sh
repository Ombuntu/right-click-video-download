#!/bin/bash
# Registers the native messaging host with Firefox and every Chromium-family browser that has
# a profile in ~/.config, pointing them at video_download_host.py in this checkout, so a
# `git pull` updates it. Run it again after installing a new browser.
#   ./install.sh              register
#   ./install.sh --uninstall  remove the registrations
set -euo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
HOST=org.ombuntu.video_download
FIREFOX_ID=right-click-video-download@ombuntu.org
CHROME_ID=gjldmedfngjdhepknoeibnbbobefipnk # fixed by the "key" in extension/manifest.json

dirs=()
if command -v firefox >/dev/null || [[ -d $HOME/.mozilla ]]; then
  dirs+=("$HOME/.mozilla/native-messaging-hosts") # also read by the Firefox snap, through the portal
fi
for b in google-chrome google-chrome-beta chromium BraveSoftware/Brave-Browser microsoft-edge vivaldi; do
  [[ -d $HOME/.config/$b ]] && dirs+=("$HOME/.config/$b/NativeMessagingHosts")
done

if [[ ${1:-} == --uninstall ]]; then
  for d in "${dirs[@]}"; do rm -f "$d/$HOST.json"; done
  echo "Removed the $HOST registrations."
  exit 0
fi

for cmd in python3 systemd-run notify-send; do
  command -v "$cmd" >/dev/null || { echo "Missing: $cmd" >&2; exit 1; }
done
if ! command -v yt-dlp >/dev/null && [[ ! -x $HOME/.local/bin/yt-dlp ]]; then
  echo "Warning: yt-dlp not found. Install it with: pipx install 'yt-dlp[default]'" >&2
fi
chmod 755 "$HERE/video_download_host.py"
((${#dirs[@]})) || { echo "No Firefox or Chromium-family browser profile found." >&2; exit 1; }

for d in "${dirs[@]}"; do
  mkdir -p "$d"
  python3 - "$d/$HOST.json" "$HOST" "$HERE/video_download_host.py" "$d" "$FIREFOX_ID" "$CHROME_ID" <<'EOF'
import json, sys
out, name, path, d, firefox_id, chrome_id = sys.argv[1:]
m = {"name": name, "description": "Runs yt-dlp for the Right-click Video Download extension",
     "path": path, "type": "stdio"}
if "mozilla" in d:
    m["allowed_extensions"] = [firefox_id]
else:
    m["allowed_origins"] = [f"chrome-extension://{chrome_id}/"]
with open(out, "w") as f:
    json.dump(m, f, indent=2)
EOF
  echo "Registered: $d/$HOST.json"
done

# Firefox loads this packed copy: snap and Flatpak Firefox open files through the desktop
# portal, which hands over only the one file picked, so an unpacked manifest.json arrives
# without the scripts next to it.
python3 - "$HERE/extension" "$HERE/right-click-video-download.xpi" <<'EOF'
import os, sys, zipfile
src, out = sys.argv[1:]
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(src):
        for name in sorted(files):
            path = os.path.join(root, name)
            z.write(path, os.path.relpath(path, src))
EOF
echo "Built: $HERE/right-click-video-download.xpi (load this one in Firefox)"
