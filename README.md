# Right-click Video Download

A Firefox and Chrome extension that adds **Download video (yt-dlp)** to the right-click menu.
Right-click a video, a link to one, or the page it is on, and your local
[yt-dlp](https://github.com/yt-dlp/yt-dlp) downloads it into your Videos folder, using the
browser's own cookies for that site, so videos you can only watch when signed in download too.

Made for [Ombuntu](https://github.com/Ombuntu/Ombuntu); works on any Linux desktop with a
systemd user session.

## How it works

A browser extension cannot run programs, so there are two parts:

- **`extension/`**: the menu item. On click it picks a URL: the link you right-clicked;
  else the embedded frame the video is in; else, for a video in a feed (X, Mastodon and
  similar), the post it belongs to, found from the link on the post's timestamp; else the
  page. It collects the browser's cookies for that URL and sends both to the helper through
  the browser's native messaging.
- **`video_download_host.py`**: the helper the browser starts. It writes the cookies to a
  private temporary `cookies.txt` (mode 0600), starts yt-dlp as a background systemd user unit
  (so closing the browser does not stop the download), deletes the cookie file when yt-dlp
  finishes, and shows a desktop notification: *Downloading*, then *Downloaded* or
  *Download failed* with yt-dlp's error.

Only the cookies for the site you clicked are passed, and only to the helper on your machine.

The page URL is used rather than the `<video>` element's source because most sites play
video from a `blob:` URL that nothing outside the page can fetch; yt-dlp finds the video
on the page instead. Only that one video is downloaded, never the whole playlist it is in.

## Install

These steps are for Ubuntu; other distributions need the same packages under their own
names.

1. **Install what it needs.** yt-dlp downloads the video, ffmpeg joins the video and audio
   streams, deno is the JavaScript runtime yt-dlp uses to unlock YouTube, and
   `notify-send` shows the notifications.

   ```bash
   sudo apt install git pipx ffmpeg libnotify-bin
   pipx install 'yt-dlp[default]'
   curl -fsSL https://deno.land/install.sh | sh
   ```

   Keep yt-dlp current with `pipx upgrade yt-dlp`; sites change, and old versions stop
   working.

2. **Get the code and register the helper.**

   ```bash
   git clone https://github.com/Ombuntu/right-click-video-download.git ~/.local/share/right-click-video-download
   ~/.local/share/right-click-video-download/install.sh
   ```

   `install.sh` registers the helper with Firefox and with each Chromium-family browser
   that has a profile in `~/.config` (Chrome, Chromium, Brave, Edge, Vivaldi), and packs the
   extension into `right-click-video-download.xpi` for Firefox. Run it again after
   installing another browser.

3. **Load the extension in Chrome** (or Chromium, Brave, Edge, Vivaldi):
   1. Open `chrome://extensions` (in Edge, `edge://extensions`).
   2. Turn on **Developer mode** (top right).
   3. Click **Load unpacked** and choose
      `~/.local/share/right-click-video-download/extension`.
   4. Check that the card reads **Right-click Video Download** with the ID
      `gjldmedfngjdhepknoeibnbbobefipnk`. The helper only answers that ID; the `key` in the
      manifest keeps it the same on every machine.

4. **Load the extension in Firefox** (121 or newer; the snap works):
   1. Open `about:debugging#/runtime/this-firefox`.
   2. Click **Load Temporary Add-on...** and choose
      `~/.local/share/right-click-video-download/right-click-video-download.xpi`. Pick the
      `.xpi`, not `manifest.json`: the snap and Flatpak builds receive only the file you pick,
      so the scripts beside the manifest would never arrive and the menu item would be
      missing.
   3. Firefox warns that `key` is an unexpected property. That field is Chrome's; Firefox
      ignores it.

   Release Firefox removes unsigned extensions when it restarts. To keep it, sign it as an
   unlisted add-on on [addons.mozilla.org](https://addons.mozilla.org/developers/) (free
   and automatic, for example with `npx web-ext sign --channel unlisted` in the `extension`
   folder) and install the signed `.xpi` from `about:addons`.

5. **Reload the tabs** that were already open, then right-click a video and choose
   **Download video (yt-dlp)**. A *Downloading* notification appears, then *Downloaded*.

## Update

```bash
git -C ~/.local/share/right-click-video-download pull
~/.local/share/right-click-video-download/install.sh
```

Then click the reload arrow on the extension's card in `chrome://extensions`, or in Firefox
remove it in `about:debugging` and load the new `.xpi`, and reload open tabs.

## Use

Right-click and choose **Download video (yt-dlp)**. Downloads are saved as
`Title [id].ext` in your Videos folder (`xdg-user-dir VIDEOS`).

Tabs that were open before the extension was installed or updated still send the page URL
for videos in a feed (the whole timeline, which yt-dlp cannot use); reload them once.

Some players, YouTube's among them, replace the browser's menu with their own when you
right-click the video itself. Right-click next to the player or on a video's thumbnail link
instead, or in Firefox hold **Shift** while right-clicking.

Logs: `journalctl --user -u 'video-download-*'`

## Uninstall

Remove the extension from the browser, then:

```bash
~/.local/share/right-click-video-download/install.sh --uninstall
rm -rf ~/.local/share/right-click-video-download
```

## Test

`python3 test_host.py` checks the cookie file format and the native messaging framing,
without a browser, network or systemd.

## License

MIT; see [LICENSE](LICENSE).
